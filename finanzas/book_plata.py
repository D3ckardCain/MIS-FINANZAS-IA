"""Plata: dos productos, cashback y retenciones de filas sin doble conteo global."""
from .book import _hash
from .intake import plain
from .ledger import Evidence, Kind, Movement, Origin, _sum
from .plata import PlataReader
from .storage import movement_id
from decimal import Decimal, InvalidOperation
from hashlib import sha256


def prepare(book,doc,content):
    identifier=doc['id']
    plan=dict(document_id=identifier,institution='plata',revision=doc['revision'],status='blocked',can_confirm=False,
              issues=[],warnings=[],periods=[],movements=[],transfers=[],transfer_candidates=[])
    is_image=doc['result'].get('format')=='image'
    ocr_lines=[]
    if is_image:
        source=doc['result'].get('ocr') or {}
        ocr_lines=source.get('lines') or []
        plan['source_format']='image_ocr'
        if not ocr_lines:
            plan['issues'].append('La imagen no conserva líneas OCR revisables; no se interpreta como estado vacío.')
            return plan,()
        if source.get('document_id')!=doc['id'] or sha256(content).hexdigest()!=doc['id']:
            plan['issues'].append('La evidencia OCR no corresponde al original cargado.')
            return plan,()
        if source.get('issues'):
            plan['issues'].extend(source['issues'])
        plan['ocr_evidence']={'original_id':doc['id'],'image_format':source.get('image_format'),
            'original_size':source.get('original_size'),'working_size':source.get('working_size'),
            'orientation_applied':source.get('orientation_applied'),'languages':source.get('languages'),
            'issues':source.get('issues',[]),'lines':ocr_lines}
        for line in ocr_lines:
            try:confidence=Decimal(str(line['confidence']))
            except (KeyError,InvalidOperation,TypeError):
                plan['issues'].append('Falta confianza verificable en una línea OCR.');continue
            if not confidence.is_finite() or confidence<Decimal('85'):
                plan['issues'].append('Confianza OCR insuficiente en '+str(line.get('id','línea desconocida'))+'.')
    for lane in ('debit','investments'):
        view=doc['result']['views'].get(lane,{})
        required_mode='ocr' if is_image else 'specialized'
        if view.get('status')!='extracted' or view.get('mode')!=required_mode:
            plan['issues'].append('Plata requiere ambas vistas completas y conciliadas para confirmar los dos productos.')
            return plan,()
    try:
        if is_image:
            preview=PlataReader().read_pages(['\n'.join(line.get('text','') for line in ocr_lines)],doc['id'],ocr=True)
        else:preview=PlataReader().read_pdf(content)
    except ValueError as error:
        plan['issues'].append(str(error));return plan,()
    if is_image and len(preview.investment_accounts)>1:
        plan['issues'].append('Plata OCR con varias cuentas Ahorro Flexible requiere citas por CLABE; pendiente.')
        plan['state_hash']=book._state_hash();plan['plan_hash']=_hash(plan)
        return plan,()
    if is_image:
        ocr_by_line={index:line for index,line in enumerate(ocr_lines,1)}
        def summary_line(lane,label,amount):
            title='plata cuenta clabe' if lane=='debit' else 'ahorro flexible clabe'
            start=next((i for i,line in enumerate(ocr_lines) if title in line.get('text','').casefold()),None)
            if start is None:return None
            stop=len(ocr_lines)
            for i,line in enumerate(ocr_lines[start+1:],start+1):
                folded=line.get('text','').casefold()
                boundary=('ahorro flexible clabe' in folded) if lane=='debit' else (
                    'movimientos de ' in folded or folded.strip()=='total')
                if boundary:
                    stop=i;break
            needle=format(amount.copy_abs(),'f')
            found=next(((i+1,line) for i,line in enumerate(ocr_lines[start:stop],start)
                if label.casefold() in line.get('text','').casefold() and needle in line.get('text','')),None)
            return found
    plan['issues'].extend(preview.aggregate_issues)
    candidate_evidence=set()
    investment_rows=[row for product in preview.investment_accounts for row in product.rows]
    for pair in preview.transfer_candidates:
        source=next(row for row in preview.debit.rows if row.evidence_id==pair.source_evidence)
        destination=next(row for row in investment_rows if row.evidence_id==pair.destination_evidence)
        candidate_evidence.update((pair.source_evidence,pair.destination_evidence))
        plan['transfer_candidates'].append(dict(status=pair.status,amount=str(pair.amount),
            source=dict(product='Plata Cuenta',operation_date=str(source.operation_date),posting_date=str(source.posting_date),
                description=source.description,amount=str(source.amount),locator=f'pagina {source.page}, linea {source.line}'),
            destination=dict(product='Ahorro Flexible',operation_date=str(destination.operation_date),posting_date=str(destination.posting_date),
                description=destination.description,amount=str(destination.amount),locator=f'pagina {destination.page}, linea {destination.line}')))
    movements=[];terms={}
    all_products=(preview.debit,*preview.investment_accounts)
    for product in all_products:
        lane=product.lane
        summary=product.summary
        plan['issues'].extend(product.issues+product.timing_issues)
        if any(a.posting_date>b.posting_date for a,b in zip(product.rows,product.rows[1:])):
            plan['issues'].append('Fechas de cargo Plata no cronológicas en '+lane+'.')
        account='plata:'+product.account_fingerprint
        product_name='Plata Cuenta' if lane=='debit' else 'Ahorro Flexible'
        period=dict(document_id=identifier,institution='plata',lane=lane,account=account,
            account_fingerprint=product.account_fingerprint,product_name=product_name,unit='MXN',start=str(preview.period_start),
            end=str(preview.period_end),initial=str(summary.initial),final=str(summary.final))
        plan['periods'].append(period);book._check_period(plan,period,label='producto Plata '+lane)
        for row in product.rows:
            locator=f'pagina {row.page}, linea {row.line}'
            if row.currency!='MXN' or row.exchange_rate!=1:
                plan['issues'].append('Moneda o conversión Plata requiere revisión: '+locator);continue
            kind=Kind.WITHDRAWAL if row.amount<0 else Kind.CONTRIBUTION
            origin=Origin.UNKNOWN;transfer=None
            if row.category=='interest_received':kind=Kind.INTEREST;origin=None
            elif row.category=='isr_withholding':kind=Kind.WITHHOLDING;origin=None
            elif row.category=='commission':kind=Kind.FEE;origin=None
            elif row.category=='vat_paid':kind=Kind.VAT_PAID;origin=None
            elif row.category=='cashback_contribution':origin=Origin.CASHBACK
            elif row.category in ('own_transfer_out','own_transfer_in'):
                if row.evidence_id not in candidate_evidence:
                    plan['issues'].append('Traspaso propio Plata sin pareja única: '+lane+', '+locator);continue
                # Igualdad de fecha/importe solo sugiere una pareja; el usuario debe
                # revisar ambas evidencias y declarar propiedad en el conciliador común.
            elif row.category not in ('spei_in','spei_out'):
                plan['issues'].append('Concepto Plata sin normalización: '+locator);continue
            if row.amount==0 and kind!=Kind.WITHHOLDING:
                plan['issues'].append('Importe cero Plata sin tipo admitido: '+locator);continue
            movement=Movement(movement_id('plata',account,'document:'+identifier+':'+locator),account,'MXN',
                row.posting_date,kind,row.amount.copy_abs(),Evidence(identifier,locator),origin,transfer)
            movements.append(movement)
            movement_plan=plain(movement)|dict(institution='plata',lane=lane,account_fingerprint=product.account_fingerprint,
                product_name=product_name,description=row.description,category=row.category,
                operation_date=str(row.operation_date),posting_date=str(row.posting_date),reference=row.reference,
                outside_period=row.outside_period)
            if is_image:
                line=ocr_by_line.get(row.line)
                if line is None:
                    plan['issues'].append('Falta vínculo entre movimiento Plata y línea OCR '+locator+'.')
                else:movement_plan['ocr_evidence']={key:line.get(key) for key in ('id','text','confidence','box')}
            plan['movements'].append(movement_plan)
        if not any(m.kind==Kind.WITHHOLDING and m.account==account for m in movements):
            if summary.isr_withheld_printed==0:
                zero=Movement(movement_id('plata',account,'document:'+identifier+':isr-summary'),account,'MXN',
                    preview.period_end,Kind.WITHHOLDING,summary.isr_withheld_printed.copy_abs(),
                    Evidence(identifier,'resumen '+lane+' cuenta '+product.account_fingerprint[:12]+': ISR retenido'))
                movements.append(zero);zero_plan=plain(zero)|dict(lane=lane,description='ISR cero publicado en resumen')
                if is_image:
                    source_line=summary_line(lane,'ISR retenido',summary.isr_withheld_printed)
                    if source_line:zero_plan['ocr_evidence']={key:source_line[1].get(key) for key in ('id','text','confidence','box')}
                    else:plan['issues'].append('Falta evidencia OCR del ISR publicado en resumen '+lane+'.')
                plan['movements'].append(zero_plan)
            else:plan['issues'].append('ISR Plata no nulo sin fila individual en '+lane+'.')
        selected=[m for m in movements if m.account==account]
        for label,reported,calculated in (
            ('Cierre',summary.final,_sum((summary.initial,*(m.signed_amount for m in selected)))),
            ('Depósitos y rendimientos',summary.deposits_and_income,_sum(m.amount for m in selected if m.kind in (Kind.CONTRIBUTION,Kind.INTEREST))),
            ('Interés',summary.gross_income_reported,_sum(m.amount for m in selected if m.kind==Kind.INTEREST)),
            ('ISR',summary.isr_withheld_printed.copy_abs(),_sum(m.amount for m in selected if m.kind==Kind.WITHHOLDING)),
            ('Comisiones',summary.commissions_printed.copy_abs(),_sum(m.amount for m in selected if m.kind==Kind.FEE)),
            ('IVA',summary.vat_withheld_printed.copy_abs(),_sum(m.amount for m in selected if m.kind==Kind.VAT_PAID))):
            if reported!=calculated:plan['issues'].append(label+' Plata no coincide tras normalizar '+lane+'; no se ajusta.')
        terms[product.account_fingerprint]={key:plain(getattr(summary,key)) for key in
            ('annual_rate_reported','average_balance_reported','gat_nominal_reported','gat_real_reported')}
    plan['reported_terms']=terms
    plan['aggregate_isr_basis']=preview.aggregate_isr_basis
    plan['aggregate_reported']=plain(preview.aggregate)
    plan['annex_pages']=plain(preview.annex_pages)
    plan['warnings'].extend([
        'Cada CLABE se conserva como cuenta independiente; el Total Plata es solo control y nunca crea una cuenta adicional.',
        'Cashback es aportación con origen cashback. Las parejas de traspaso son candidatas: ambas patas conservan origen pendiente hasta vincularlas manualmente después de revisar las dos evidencias y declarar propiedad.',
        'Interés e ISR se registran desde las filas; depósitos/rendimientos combinados, ISR informativo global y anexo fiscal no generan movimientos adicionales.',
        'La fecha efectiva usa el cargo publicado, conservando también operación y período. Filas posteriores al corte bloquean todo el lote; no se cambian de fecha.',
        'Los SPEI conservan origen pendiente. Referencias ausentes siguen desconocidas y las evidencias se identifican por documento/página/línea, sin deduplicar por importe.',
        'No se infiere reinversión por dejar el interés en ahorro; tasas y GAT son datos históricos publicados.'])
    plan['issues']=list(dict.fromkeys(plan['issues']))
    if not plan['issues']:plan.update(status='ready',can_confirm=True)
    plan['state_hash']=book._state_hash();plan['plan_hash']=_hash(plan)
    return plan,tuple(movements)
