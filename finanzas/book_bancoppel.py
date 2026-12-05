"""Normalización de cuenta de paso BanCoppel, separada de productos de inversión."""
import json
from decimal import Decimal, InvalidOperation
from hashlib import sha256

from .bancoppel import BanCoppelDebitReader
from .book import _hash
from .intake import Inbox, plain
from .ledger import Evidence, Kind, Movement, Origin, _sum
from .readers import fold
from .storage import movement_id


def prepare(book, doc, content):
    identifier=doc['id']
    is_image=doc['result'].get('format')=='image'
    plan=dict(document_id=identifier,institution='bancoppel',revision=doc['revision'],status='blocked',can_confirm=False,
              issues=[],warnings=[],periods=[],movements=[],transfers=[])
    view=doc['result']['views'].get('debit',{})
    expected_mode='ocr' if is_image else 'specialized'
    if view.get('status')!='extracted' or view.get('mode')!=expected_mode:
        plan['issues'].append('BanCoppel requiere lectura OCR local de la imagen o lectura específica del débito PDF.');return plan,()
    ocr_lines=[]
    if is_image:
        source=doc['result'].get('ocr') or {}
        ocr_lines=source.get('lines') or []
        plan['source_format']='image_ocr'
        if not ocr_lines or source.get('document_id')!=identifier or sha256(content).hexdigest()!=identifier:
            plan['issues'].append('La evidencia OCR BanCoppel no corresponde al original o está incompleta.')
        plan['ocr_evidence']=dict(original_id=identifier,image_format=source.get('image_format'),
            original_size=source.get('original_size'),working_size=source.get('working_size'),
            orientation_applied=source.get('orientation_applied'),languages=source.get('languages'),
            issues=source.get('issues',[]),lines=ocr_lines)
        plan['issues'].extend(source.get('issues') or [])
        for line in ocr_lines:
            try:confidence=Decimal(str(line['confidence']))
            except (KeyError,InvalidOperation,TypeError):
                plan['issues'].append('Falta confianza verificable en una línea OCR BanCoppel.');continue
            if not confidence.is_finite() or confidence<Decimal('85'):
                plan['issues'].append('Confianza OCR insuficiente en '+str(line.get('id','línea desconocida'))+'.')
        if plan['issues']:
            plan['issues']=list(dict.fromkeys(plan['issues']));return plan,()
    try:
        reader=BanCoppelDebitReader()
        preview=reader.read_ocr_lines(ocr_lines,identifier) if is_image else reader.read_pdf(content)
    except ValueError as error:
        plan['issues'].append(str(error));return plan,()
    if not preview.reconciled:
        plan['issues'].extend(dict.fromkeys(preview.issues+preview.detail_issues));return plan,()
    if not preview.account_fingerprint:
        plan['issues'].append('Falta identidad de cuenta BanCoppel publicada.');return plan,()
    if not preview.economic_identity_fingerprint:
        plan['issues'].append('Falta identidad económica BanCoppel respaldada por CLABE completa.');return plan,()
    if preview.unit!='MXN':
        plan['issues'].append('Falta moneda nacional explícita o hay moneda contradictoria: no se supone MXN.');return plan,()
    account='bancoppel:'+preview.account_fingerprint
    plan['economic_identity_fingerprint']=preview.economic_identity_fingerprint
    for (prior_document_id,payload) in book.db.execute('SELECT document_id,plan_json FROM book_batches WHERE document_id<>?',(identifier,)):
        # Old plans did not persist the full-CLABE identity. Re-read only prior
        # BanCoppel sources for this same legacy ledger account before extending it.
        try:
            prior=json.loads(payload)
        except (TypeError, ValueError):
            continue
        if prior.get('institution')!='bancoppel' or not any(p.get('account')==account for p in prior.get('periods',[])):
            continue
        stored=prior.get('economic_identity_fingerprint')
        if stored is None:
            with Inbox(book.inbox_path) as inbox:
                try:
                    original=inbox.original(prior_document_id)
                except ValueError:
                    original=None
            if original is None:
                plan['issues'].append('No puede verificarse la identidad económica del período BanCoppel previo; se mantiene pendiente.')
                continue
            try:
                stored=BanCoppelDebitReader().read_pdf(original).economic_identity_fingerprint
            except ValueError:
                stored=None
        if stored!=preview.economic_identity_fingerprint:
            plan['issues'].append('La CLABE de este período contradice la identidad económica confirmada para la cuenta.')
            break
    summary=preview.summary
    period=dict(document_id=identifier,lane='debit',account=account,unit='MXN',
        start=str(preview.period_start),end=str(preview.period_end),initial=str(summary.initial),final=str(summary.final),role='transit')
    plan['periods'].append(period);book._check_period(plan,period,label='cuenta de paso')
    movements=[]
    capital={'transfer','transfer_return','cash_deposit','debit_movement'}
    ocr_by_line={index:line for index,line in enumerate(ocr_lines,1)}
    for row in preview.entries:
        locator=f'imagen OCR, linea {row.line}' if is_image else f'pagina {row.page}, linea {row.line}'
        origin=None
        if row.direction not in ('deposit','withdrawal'):
            plan['issues'].append('Dirección BanCoppel sin conciliar: '+locator);continue
        if row.category=='interest' and row.direction=='deposit': kind=Kind.INTEREST
        elif row.category in ('commission','commission_vat') and row.direction=='withdrawal':kind=Kind.FEE
        elif row.category in capital:
            kind=Kind.CONTRIBUTION if row.direction=='deposit' else Kind.WITHDRAWAL
            origin=Origin.UNKNOWN
        else:
            plan['issues'].append('Concepto BanCoppel sin normalización: '+locator);continue
        movement=Movement(movement_id('bancoppel',account,'document:'+identifier+':'+locator),account,'MXN',
            row.effective_date,kind,row.amount,Evidence(identifier,locator),origin)
        movements.append(movement)
        movement_plan=plain(movement)|dict(lane='debit',role='transit',
            category=row.category,description=row.description,reference=row.reference)
        if is_image:
            source_line=ocr_by_line.get(row.line)
            if source_line is None:
                plan['issues'].append('Movimiento BanCoppel sin vínculo a línea OCR: '+locator)
            else:movement_plan['ocr_evidence']={key:source_line.get(key) for key in ('id','text','confidence','box','words')}
        plan['movements'].append(movement_plan)
    summary_start=next((index for index,line in enumerate(ocr_lines)
        if 'resumen de la cuenta' in str(line.get('text','')).casefold()),None) if is_image else None
    if is_image:
        plan['summary_ocr_evidence']=ocr_lines[summary_start:] if summary_start is not None else []
        if summary_start is None:plan['issues'].append('La imagen no contiene evidencia OCR del resumen de la cuenta.')
    # Cero explícito en el bloque de intereses: evidencia, sin cargo monetario extra.
    retained=Movement(movement_id('bancoppel',account,'document:'+identifier+':isr-summary'),account,'MXN',
        preview.period_end,Kind.WITHHOLDING,summary.withholding,Evidence(identifier,
            'imagen OCR, resumen: retención publicada' if is_image else f'pagina {summary.page}: retención del resumen'))
    movements.append(retained)
    retained_plan=plain(retained)|dict(lane='debit',role='transit',description='ISR publicado en resumen')
    if is_image and plan.get('summary_ocr_evidence'):
        retained_line=next((line for line in plan['summary_ocr_evidence']
            if 'menos retencion' in fold(str(line.get('text','')))),None)
        retained_plan['ocr_evidence']={key:retained_line.get(key) for key in ('id','text','confidence','box','words')} if retained_line else None
        if retained_line is None:plan['issues'].append('La retención BanCoppel no tiene vínculo OCR con el resumen publicado.')
    plan['movements'].append(retained_plan)
    def total(kind,category=None):
        return _sum(m.amount for m,record in zip(movements,plan['movements'])
                    if m.kind==kind and (category is None or record.get('category')==category))
    checks=[('Cierre',summary.final,_sum((summary.initial,*(m.signed_amount for m in movements)))),
            ('Depósitos',summary.deposits,total(Kind.CONTRIBUTION)),
            ('Retiros',summary.withdrawals,total(Kind.WITHDRAWAL)),
            ('Interés',summary.interest_gross,total(Kind.INTEREST)),
            ('Comisiones',summary.commissions,total(Kind.FEE,'commission')),
            ('IVA de comisiones',summary.commission_vat,total(Kind.FEE,'commission_vat')),
            ('ISR',summary.withholding,total(Kind.WITHHOLDING))]
    for name,reported,calculated in checks:
        if reported!=calculated:plan['issues'].append(name+' BanCoppel no coincide después de normalizar; no se ajusta.')
    plan['reported_terms']=dict(annual_rate_reported=plain(summary.annual_rate_reported))
    plan['warnings'].extend([
        'Cuenta de paso: efectivo, SPEI, traspasos y devoluciones son aportaciones/reducciones, no rendimientos.',
        'El origen del capital y las contrapartidas permanecen pendientes; no se acredita capital externo ni vínculo propio solo por fecha o importe.',
        'Comisiones e IVA de comisiones se registran una sola vez desde las filas, como cargos operativos, separados del ISR.',
        'Solo un pago de interés explícito se registra como interés; no se inventa rendimiento ni se usa una tasa para estimarlo.',
        'Las fechas MM/DD se resuelven con el período interno, incluido el cambio de año; el detalle inverso conserva su evidencia.',
        'Solo se confirma débito. La pestaña de inversiones no genera un producto, saldo ni traslado adicional.'])
    plan['issues']=list(dict.fromkeys(plan['issues']))
    if not plan['issues']:plan.update(status='ready',can_confirm=True)
    plan['state_hash']=book._state_hash();plan['plan_hash']=_hash(plan)
    return plan,tuple(movements)
