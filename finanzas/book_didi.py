"""DiDi: una cuenta remunerada; depósitos incluyen el interés ya cobrado."""
from decimal import Decimal
from .book import _hash
from .didi import DidiReader
from .intake import plain
from .ledger import Evidence, Kind, Movement, Origin, _sum
from .storage import movement_id


def prepare(book, doc, content):
    identifier=doc['id']
    is_image=doc['result'].get('format')=='image'
    plan=dict(document_id=identifier,institution='didi',revision=doc['revision'],status='blocked',can_confirm=False,
              issues=[],warnings=[],periods=[],movements=[],transfers=[])
    for lane in ('debit','investments'):
        view=doc['result']['views'].get(lane,{})
        expected_mode='ocr' if is_image else 'specialized'
        if view.get('status')!='extracted' or view.get('mode')!=expected_mode:
            plan['issues'].append('DiDi requiere ambas vistas completas y específicas de la misma cuenta.');return plan,()
    ocr_lines=[]
    if is_image:
        source=doc['result'].get('ocr') or {}
        ocr_lines=source.get('lines') or []
        plan['source_format']='image_ocr'
        plan['ocr_evidence']=dict(original_id=identifier,image_format=source.get('image_format'),
            original_size=source.get('original_size'),working_size=source.get('working_size'),
            languages=source.get('languages'),issues=source.get('issues',[]),lines=ocr_lines)
        quality_issues=[issue for issue in source.get('issues',[]) if 'Baja confianza OCR' in issue or 'No se reconoció texto' in issue]
        quality_issues.extend('Baja confianza OCR: '+str(line.get('id','línea sin ID'))
            for line in ocr_lines if Decimal(str(line.get('confidence','0')))<Decimal('85'))
        if quality_issues:
            plan['issues'].extend(quality_issues)
            return plan,()
    try:
        reader=DidiReader('investments')
        preview=(reader.read_ocr_lines(ocr_lines,identifier) if is_image else reader.read_pdf(content))
    except ValueError as error:
        plan['issues'].append(str(error));return plan,()
    if not preview.reconciled:
        plan['issues'].extend(dict.fromkeys(preview.issues+preview.detail_issues));return plan,()
    if not preview.account_fingerprint:
        plan['issues'].append('Falta identidad de cuenta DiDi publicada.');return plan,()
    summary=preview.summary;account='didi:'+preview.account_fingerprint
    ocr_by_line={index:line for index,line in enumerate(ocr_lines,1)}
    if is_image:
        summary_end=next((index for index,line in enumerate(ocr_lines)
            if 'Tasa de rendimiento anual fija' in line.get('text','')
            or 'Detalles de movimientos' in line.get('text','')),len(ocr_lines))
        plan['summary_ocr_evidence']=ocr_lines[:summary_end]
    period=dict(document_id=identifier,lane='investments',account=account,unit='MXN',
        start=str(preview.period_start),end=str(preview.period_end),initial=str(summary.initial),final=str(summary.final),
        shared_account=True,view_lanes=['debit','investments'])
    plan['periods'].append(period);book._check_period(plan,period,label='cuenta remunerada DiDi')
    movements=[];zero_interest=[]
    for row in preview.entries:
        source_line=ocr_by_line.get(row.line) if is_image else None
        locator=f'imagen OCR, linea {row.line}' if is_image else f'pagina {row.page}, linea {row.line}'
        if is_image and source_line is None:
            plan['issues'].append('Movimiento DiDi sin vínculo a línea OCR: '+locator);continue
        origin=None
        if row.category=='interest' and row.direction=='deposit': kind=Kind.INTEREST
        elif row.category=='transfer_unmatched' and row.direction in ('deposit','withdrawal'):
            kind=Kind.CONTRIBUTION if row.direction=='deposit' else Kind.WITHDRAWAL
            origin=Origin.UNKNOWN
        else:
            plan['issues'].append('Tipo DiDi sin normalización: '+locator);continue
        if not row.reference:
            plan['issues'].append('Referencia DiDi ausente: '+locator);continue
        if row.amount==0 and kind==Kind.INTEREST:
            zero_interest.append(dict(reference=row.reference,effective_date=str(row.effective_date),locator=locator));continue
        if row.amount<=0:
            plan['issues'].append('Transferencia DiDi sin importe positivo: '+locator);continue
        # El folio identifica evidencia de la cuenta y período, no todos los años.
        reference='period:'+period['start']+':'+period['end']+':'+row.reference
        movement=Movement(movement_id('didi',account,reference),account,'MXN',row.effective_date,kind,row.amount,
                          Evidence(identifier,locator),origin)
        movements.append(movement)
        movement_plan=plain(movement)|dict(lane='investments',shared_account=True,
            reference=row.reference,description='Rendimientos cobrados' if kind==Kind.INTEREST else
            'Transferencia entrante' if row.direction=='deposit' else 'Transferencia saliente')
        if is_image:movement_plan['ocr_evidence']={key:source_line.get(key) for key in ('id','text','confidence','box')}
        plan['movements'].append(movement_plan)
    # El formato con retención no nula queda bloqueado por el lector; cero sí está publicado.
    retained_locator=f'imagen OCR, resumen: impuesto retenido' if is_image else f'pagina {summary.page}: impuesto retenido del resumen'
    retained=Movement(movement_id('didi',account,'period:'+period['start']+':'+period['end']+':isr-summary'),
        account,'MXN',preview.period_end,Kind.WITHHOLDING,summary.withholding,
        Evidence(identifier,retained_locator))
    movements.append(retained)
    retained_plan=plain(retained)|dict(lane='investments',shared_account=True,description='ISR publicado en resumen')
    if is_image:
        retained_line=next((line for line in ocr_lines if 'Impuesto retenido' in line.get('text','')
            or 'Total de impuestos deducidos' in line.get('text','')),None)
        if retained_line is None:
            plan['issues'].append('Resumen DiDi sin vínculo OCR para el ISR publicado.')
        else:retained_plan['ocr_evidence']={key:retained_line.get(key) for key in ('id','text','confidence','box')}
    plan['movements'].append(retained_plan)
    incoming=_sum(m.amount for m in movements if m.kind==Kind.CONTRIBUTION)
    interest=_sum(m.amount for m in movements if m.kind==Kind.INTEREST)
    checks=[('Cierre',summary.final,_sum((summary.initial,*(m.signed_amount for m in movements)))),
            ('Depósitos incluyendo rendimientos',summary.deposits,_sum((incoming,interest))),
            ('Retiros',summary.withdrawals,_sum(m.amount for m in movements if m.kind==Kind.WITHDRAWAL)),
            ('Rendimientos',summary.interest,interest),
            ('ISR',summary.withholding,_sum(m.amount for m in movements if m.kind==Kind.WITHHOLDING))]
    for label,reported,calculated in checks:
        if reported!=calculated:plan['issues'].append(label+' DiDi no coincide después de normalizar; no se ajusta.')
    plan['zero_interest_observations']=zero_interest
    plan['reported_terms']=dict(annual_rates_reported=plain(preview.annual_rates_reported),
        rate_disclosure=preview.rate_disclosure,average_balance_reported=plain(summary.average))
    plan['warnings'].extend([
        'Ambas pestañas describen la misma cuenta remunerada DiDi: se confirma una sola cuenta y no se crea un traslado entre vistas.',
        'Depósitos del resumen incluye rendimientos: las aportaciones son las entradas de capital, y el interés se registra una sola vez desde su fila.',
        'Transferencias con origen/contrapartida pendientes no se convierten en capital externo ni se enlazan por coincidencia de importe.',
        'Se conservan folios, fechas de cobro, tasas publicadas y texto de escalones/topes; no se aplica una tasa única ni se inventa su vigencia.',
        'Los saldos iniciales son anclas; períodos superpuestos o diferencias se bloquean, sin ajustes ficticios.'])
    plan['issues']=list(dict.fromkeys(plan['issues']))
    if not plan['issues']:plan.update(status='ready',can_confirm=True)
    plan['state_hash']=book._state_hash();plan['plan_hash']=_hash(plan)
    return plan,tuple(movements)
