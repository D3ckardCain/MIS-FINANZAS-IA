"""Hey: pagos de efectivo, observaciones contractuales y renovaciones revisadas."""
from dataclasses import replace
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from .book import _hash
from .hey import HeyReader
from .intake import plain
from .ledger import Evidence, Kind, Movement, Origin, _sum
from .storage import movement_id
from .term_evidence import document_term_observation


def prepare(book,doc,content,*,currency_confirmation=None,password=None,operation_review=None):
    identifier=doc['id']
    plan=dict(document_id=identifier,institution='hey',revision=doc['revision'],status='blocked',can_confirm=False,
        issues=[],warnings=[],periods=[],movements=[],transfers=[],term_snapshots=[],renewal_proposals=[],
        zero_interest_observations=[],currency_confirmation_required=False,currency_confirmation=None,password_required=False)
    if password is not None and not isinstance(password,str):
        plan['issues'].append('La contraseña debe ser texto.');return plan,()
    is_image=doc['result'].get('institution')=='hey' and doc['result'].get('format')=='image'
    ocr_lines=[]
    if is_image:
        source=doc['result'].get('ocr') or {}
        ocr_lines=source.get('lines') or []
        plan['source_format']='image_ocr'
        if not ocr_lines or source.get('document_id')!=identifier or sha256(content).hexdigest()!=identifier:
            plan['issues'].append('La evidencia OCR Hey no corresponde al original o está incompleta.')
        plan['ocr_evidence']=dict(original_id=identifier,image_format=source.get('image_format'),
            original_size=source.get('original_size'),working_size=source.get('working_size'),
            orientation_applied=source.get('orientation_applied'),languages=source.get('languages'),
            issues=source.get('issues',[]),lines=ocr_lines)
        for line in ocr_lines:
            try:confidence=Decimal(str(line['confidence']))
            except (KeyError,InvalidOperation,TypeError):
                plan['issues'].append('Falta confianza verificable en una línea OCR Hey.');continue
            if not confidence.is_finite() or confidence<Decimal('85'):
                plan['issues'].append('Confianza OCR insuficiente en '+str(line.get('id','línea desconocida'))+'.')
        plan['issues'].extend(source.get('issues') or [])
    for lane in ('debit','investments'):
        view=doc['result']['views'].get(lane,{})
        expected='ocr' if is_image else 'specialized'
        if view.get('status')!='extracted' or view.get('mode')!=expected:
            plan['issues'].append('Hey requiere lecturas conciliables de cuenta y pagarés para el mismo original.');return plan,()
    if plan['issues']:
        plan['issues']=list(dict.fromkeys(plan['issues']));return plan,()
    try:
        preview=(HeyReader().read_ocr_lines(ocr_lines,identifier) if is_image
                 else HeyReader().read_pdf(content,password=password))
    except ValueError as error:
        plan['password_required']='protegido' in str(error)
        plan['issues'].append(str(error));return plan,()
    cash=preview.cash_summary;investment=preview.investment_summary
    plan['issues'].extend(preview.cash_issues+preview.investment_issues)
    plan['term_snapshots']=[document_term_observation(plain(c)|dict(status='documentary_observation',unit=cash.unit),
        as_of=preview.period_end,source_document=identifier,source_page=c.page,source_line=c.line,
        effective_from=c.opened,effective_to=c.maturity) for c in preview.contracts]
    if is_image:
        for snapshot,contract in zip(plan['term_snapshots'],preview.contracts):
            if contract.page==1 and 1<=contract.line<=len(ocr_lines):
                line=ocr_lines[contract.line-1]
                snapshot['ocr_evidence']={key:line.get(key) for key in ('id','text','confidence','box','words')}
    plan['renewal_proposals']=[plain(r)|dict(
        proposal_id=_hash(['hey-renewal',identifier,doc['revision'],plain(r)['source_lines']]),
        status='candidate_requires_review') for r in preview.renewal_proposals]
    if operation_review is not None and not isinstance(operation_review,dict):
        plan['issues'].append('La revisión Hey debe contener selecciones explícitas de renovación.')
    review=operation_review if isinstance(operation_review,dict) else {}
    selected=review.get('hey_reinvestment_ids',[])
    if not isinstance(selected,list) or any(not isinstance(item,str) for item in selected) or len(selected)!=len(set(selected)):
        plan['issues'].append('La selección de renovaciones Hey no tiene el formato esperado.')
        selected=[]
    known={proposal['proposal_id'] for proposal in plan['renewal_proposals']}
    if set(selected)-known:plan['issues'].append('La renovación seleccionada ya no coincide con las propuestas vigentes.')
    plan['operation_review']={'hey_reinvestment_ids':selected}
    movements_by_location={}
    plan['investment_summary_observation']=plain(investment)
    plan['portfolio_total_reported']=plain(preview.portfolio_total_reported)
    plan['warnings'].extend([
        'Se confirma la cuenta operativa y sus pagos. Pagarés, devengo y portafolio se guardan como observaciones fechadas, sin otra cuenta contable o saldo patrimonial confirmado.',
        'Principal devuelto aporta a la cuenta y la apertura reduce efectivo. Su origen/destino queda pendiente; no generan interés, capital externo ni contrapartida propia inventados.',
        'Interés bruto e ISR se registran desde las filas cobradas. El interés neto del resumen y las proyecciones no generan otro ingreso o retención.',
        'El devengo ya incluido en el saldo de inversiones no se suma como cobro. Total Vigentes al vencimiento no reemplaza al saldo actual.',
        'Las propuestas de renovación conservan las cuatro evidencias y requieren revisión: no confirman reinversión ni vuelven a registrar el interés.',
        'Se conservan referencias por categoría, fechas, tasas y GAT históricos. Aperturas/cierres son anclas; las observaciones mensuales de contratos no se suman entre meses.'])
    if preview.currency_markers and set(preview.currency_markers)!={'MXN'}:
        plan['issues'].append('Moneda Hey distinta o contradictoria; no puede sobrescribirse mediante revisión.')
    elif currency_confirmation not in (None,'MXN'):
        plan['issues'].append('Hey solo admite moneda MXN acreditada o revisada explícitamente.')
    elif cash.unit=='MXN':plan['currency_source']='document'
    elif currency_confirmation=='MXN':
        plan['currency_source']='user_review';plan['currency_confirmation']='MXN'
    else:
        plan['currency_confirmation_required']=True
        plan['issues'].append('Moneda Hey no publicada: requiere revisión expresa MXN; no se infiere por el símbolo dólar.')
    if cash.commissions!=0:
        plan['issues'].append('Comisión Hey no nula requiere mapeo específico de filas.')
    if plan['issues']:
        plan['issues']=list(dict.fromkeys(plan['issues']));return plan,()
    for snapshot in plan['term_snapshots']:snapshot['unit']='MXN'
    plan['investment_summary_observation']['unit']='MXN'
    account='hey:'+preview.account_fingerprint
    period=dict(document_id=identifier,lane='debit',account=account,unit='MXN',start=str(preview.period_start),
        end=str(preview.period_end),initial=str(cash.initial),final=str(cash.final))
    plan['periods'].append(period);book._check_period(plan,period,label='efectivo Hey')
    movements=[]
    for row in preview.entries:
        locator=f'pagina {row.page}, linea {row.line} ({row.source_extraction})'
        origin=None
        if row.category=='interest_paid':kind=Kind.INTEREST;value=row.credit
        elif row.category=='withholding':kind=Kind.WITHHOLDING;value=row.debit
        elif row.category=='principal_repayment':kind=Kind.CONTRIBUTION;value=row.credit;origin=Origin.UNKNOWN
        elif row.category=='investment_opening':kind=Kind.WITHDRAWAL;value=row.debit;origin=Origin.UNKNOWN
        else:
            plan['issues'].append('Concepto Hey sin normalización: '+locator);continue
        if value==0 and kind==Kind.INTEREST:
            plan['zero_interest_observations'].append(dict(effective_date=str(row.effective_date),contract_id=row.contract_id,locator=locator));continue
        if value<=0 and kind!=Kind.WITHHOLDING:
            plan['issues'].append('Importe Hey sin sentido positivo acreditado: '+locator);continue
        movement=Movement(movement_id('hey',account,'document:'+identifier+':'+locator),account,'MXN',row.effective_date,
            kind,value,Evidence(identifier,locator),origin)
        movements.append(movement);plan['movements'].append(plain(movement)|dict(lane='debit',category=row.category,
            description=row.description,reference=row.reference,contract_id=row.contract_id,source_extraction=row.source_extraction))
        if is_image and row.page==1 and 1<=row.line<=len(ocr_lines):
            source_line=ocr_lines[row.line-1]
            plan['movements'][-1]['ocr_evidence']={key:source_line.get(key) for key in ('id','text','confidence','box','words')}
        movements_by_location[(row.page,row.line)]=movement
    for proposal in plan['renewal_proposals']:
        if proposal['proposal_id'] not in selected:continue
        locations=[tuple(source) for source in proposal['source_lines']]
        source_rows=[]
        for location in locations:
            candidates=[entry for entry in preview.entries if (entry.page,entry.line)==location]
            if len(candidates)!=1:
                plan['issues'].append('La evidencia de la renovación no identifica una fila única; permanece pendiente.')
                source_rows=[];break
            source_rows.append(candidates[0])
        if not source_rows:continue
        expected_categories=['principal_repayment','interest_paid','withholding','investment_opening']
        if ([row.category for row in source_rows]!=expected_categories or
            len({row.effective_date for row in source_rows})!=1 or
            len({row.contract_id for row in source_rows[:3]})!=1 or
            source_rows[0].contract_id!=proposal['previous_contract'] or
            source_rows[3].contract_id!=proposal['next_contract']):
            plan['issues'].append('Las filas ya no corresponden a la propuesta de renovación; permanece pendiente.')
            continue
        if (_sum((source_rows[0].credit,source_rows[1].credit,source_rows[2].debit.copy_negate()))!=source_rows[3].debit or
            source_rows[0].credit!=Decimal(proposal['principal_returned']) or
            source_rows[1].credit!=Decimal(proposal['interest_paid']) or
            source_rows[2].debit!=Decimal(proposal['withholding']) or
            source_rows[3].debit!=Decimal(proposal['reinvested'])):
            plan['issues'].append('Principal + interés - ISR no coincide exactamente con la nueva apertura; permanece pendiente.')
            continue
        principal=movements_by_location.get(locations[0]);opening=movements_by_location.get(locations[3])
        if not principal or not opening or principal.kind!=Kind.CONTRIBUTION or opening.kind!=Kind.WITHDRAWAL:
            plan['issues'].append('La devolución de principal o la apertura no puede vincularse como movimiento; permanece pendiente.')
            continue
        for original in (principal,opening):
            index=next(i for i,movement in enumerate(movements) if movement.id==original.id)
            linked=replace(original,origin=Origin.REINVESTMENT,transfer_id=proposal['proposal_id'])
            movements[index]=linked
            entry=next(row for row in plan['movements'] if row['id']==original.id)
            entry.update(origin=linked.origin.value,transfer_id=linked.transfer_id)
        proposal.update(status='confirmed_in_plan',transfer_id=proposal['proposal_id'],
            confirmation_rule='principal_return + interest_paid - withholding == new_opening')
    if not any(m.kind==Kind.WITHHOLDING for m in movements):
        if investment.withholding_reported==0:
            zero=Movement(movement_id('hey',account,'document:'+identifier+':isr-summary'),account,'MXN',preview.period_end,
                Kind.WITHHOLDING,investment.withholding_reported,Evidence(identifier,'resumen Hey: ISR cero publicado'))
            movements.append(zero);plan['movements'].append(plain(zero)|dict(lane='debit',description='ISR cero publicado en resumen'))
        else:plan['issues'].append('ISR Hey no nulo sin retención individual acreditada.')
    for label,reported,calculated in (
        ('Cierre',cash.final,_sum((cash.initial,*(m.signed_amount for m in movements)))),
        ('Abonos',cash.credits,_sum(m.amount for m in movements if m.kind in (Kind.CONTRIBUTION,Kind.INTEREST))),
        ('Cargos',_sum((cash.withdrawals,cash.other_debits,cash.commissions)),_sum(m.amount for m in movements if m.kind in (Kind.WITHDRAWAL,Kind.WITHHOLDING))),
        ('ISR pagado',investment.withholding_reported,_sum(m.amount for m in movements if m.kind==Kind.WITHHOLDING)),
        ('Interés neto',investment.interest_reported,_sum(m.signed_amount for m in movements if m.kind in (Kind.INTEREST,Kind.WITHHOLDING)))):
        if reported!=calculated:plan['issues'].append(label+' Hey no coincide tras normalizar; no se ajusta.')
    plan['issues']=list(dict.fromkeys(plan['issues']))
    if not plan['issues']:plan.update(status='ready',can_confirm=True)
    plan['state_hash']=book._state_hash();plan['plan_hash']=_hash(plan)
    return plan,tuple(movements)
