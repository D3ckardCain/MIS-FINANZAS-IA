"""SuperTasas: efectivo pagado; posiciones a plazo como evidencia sin duplicación."""
from collections import Counter
from dataclasses import replace
from decimal import Decimal, InvalidOperation
from .book import _hash
from .intake import plain
from .ledger import Evidence, Kind, Movement, Origin, _sum
from .storage import movement_id
from .term_evidence import document_term_observation
from .supertasas import SuperTasasReader


def prepare(book,doc,content,*,currency_confirmation=None,password=None,operation_review=None):
    identifier=doc['id']
    plan=dict(document_id=identifier,institution='supertasas',revision=doc['revision'],status='blocked',can_confirm=False,
        issues=[],warnings=[],periods=[],movements=[],transfers=[],term_snapshots=[],reinvestment_proposals=[],
        currency_confirmation_required=False,currency_confirmation=None,password_required=False)
    if password is not None and not isinstance(password,str):
        plan['issues'].append('La contraseña debe ser texto.');return plan,()
    for lane in ('debit','investments'):
        view=doc['result']['views'].get(lane,{})
        if view.get('status')!='extracted' or view.get('mode')!='specialized':
            plan['issues'].append('SuperTasas requiere ambas lecturas específicas de efectivo y posiciones.');return plan,()
    try:preview=SuperTasasReader('debit').read_pdf(content,password=password)
    except ValueError as error:
        plan['password_required']='protegido' in str(error)
        plan['issues'].append(str(error));return plan,()
    summary=preview.summary
    plan['issues'].extend(preview.issues)
    plan['term_snapshots']=[document_term_observation(plain(c)|dict(status='documentary_observation',unit=summary.unit),
        as_of=preview.period_end,source_document=identifier,source_page=c.page,source_line=c.line,
        effective_from=c.opened,effective_to=c.maturity) for c in preview.contracts]
    plan['reported_terms']={key:plain(getattr(summary,key)) for key in ('annual_rate_reported','average_balance')}
    if operation_review is not None and not isinstance(operation_review,dict):
        plan['issues'].append('La revisión SuperTasas debe contener selecciones explícitas de reinversión.')
    review=operation_review if isinstance(operation_review,dict) else {}
    selected=review.get('supertasas_reinvestment_ids',[])
    if not isinstance(selected,list) or any(not isinstance(item,str) for item in selected) or len(selected)!=len(set(selected)):
        plan['issues'].append('La selección de reinversiones SuperTasas no tiene el formato esperado.')
        selected=[]
    plan['warnings'].extend([
        'Se confirma una sola cuenta de efectivo a la vista. Las dos pestañas no duplican su saldo ni generan una transferencia ficticia.',
        'Las posiciones a plazo se guardan como observaciones fechadas en el plan, con capital y proyecciones; no son nuevas cuentas, cobros ni retenciones pagadas.',
        'Abrir un plazo reduce efectivo y devolver principal lo aporta a la cuenta; su destino/origen queda pendiente, sin atribuir capital externo o reinversión.',
        'El interés a la vista se registra desde su fila una vez. Abonos incluyen ese interés y el resumen no crea un segundo cobro.',
        'Interés/ISR proyectados no sustituyen pagos efectivos ni determinan el impuesto anual. Cobros de interés a plazo sin desglose bruto/retención quedan bloqueados.',
        'Saldos iniciales/finales son anclas documentales. El cierre de efectivo no es el patrimonio total; las posiciones repetidas no se suman entre meses.'])
    if preview.currency_markers and set(preview.currency_markers)!={'MXN'}:
        plan['issues'].append('Moneda SuperTasas distinta o contradictoria; no puede sobrescribirse mediante revisión.')
    elif currency_confirmation not in (None,'MXN'):
        plan['issues'].append('SuperTasas solo admite moneda MXN acreditada o revisada explícitamente.')
    elif summary.unit=='MXN':plan['currency_source']='document'
    elif currency_confirmation=='MXN':
        plan['currency_source']='user_review';plan['currency_confirmation']='MXN'
    else:
        plan['currency_confirmation_required']=True
        plan['issues'].append('Moneda de la cuenta no publicada: requiere revisión expresa MXN, sin deducirla del símbolo dólar o del rendimiento en pesos.')
    if summary.initial is None:
        plan['issues'].append('Sin apertura publicada no se confirma efectivo; no se calcula una apertura supuesta.')
    if any(getattr(summary,k)!=0 for k in ('retention','fees','fees_vat','term_fees','term_fees_vat')):
        plan['issues'].append('Retención o comisiones no nulas requieren detalle de filas específico antes de confirmar.')
    if plan['issues']:
        plan['issues']=list(dict.fromkeys(plan['issues']));return plan,()
    for snapshot in plan['term_snapshots']:snapshot['unit']='MXN'
    account='supertasas:'+preview.account_fingerprint
    period=dict(document_id=identifier,lane='debit',account=account,unit='MXN',start=str(preview.period_start),
        end=str(preview.period_end),initial=str(summary.initial),final=str(summary.final))
    plan['periods'].append(period);book._check_period(plan,period,label='efectivo SuperTasas')
    movements=[]
    by_locator={}
    for row in preview.rows:
        locator=f'pagina {row.page}, linea {row.line}'
        if row.category=='term_interest':
            plan['issues'].append('Pago a plazo sin desglose acreditado de bruto e ISR: '+locator);continue
        if row.category=='vista_interest':kind=Kind.INTEREST;origin=None;value=row.deposit
        elif row.category in ('incoming_transfer','principal_return'):
            kind=Kind.CONTRIBUTION;origin=Origin.UNKNOWN;value=row.deposit
            if row.withdrawal!=0:plan['issues'].append('Abono SuperTasas en columna de cargo: '+locator)
        elif row.category in ('outgoing_transfer','term_opening'):
            kind=Kind.WITHDRAWAL;origin=Origin.UNKNOWN;value=row.withdrawal
            if row.deposit!=0:plan['issues'].append('Cargo SuperTasas en columna de abono: '+locator)
        else:
            plan['issues'].append('Concepto SuperTasas sin normalización: '+locator);continue
        if value<=0:
            plan['issues'].append('Importe SuperTasas sin sentido positivo acreditado: '+locator);continue
        movement=Movement(movement_id('supertasas',account,'document:'+identifier+':'+locator),account,'MXN',row.effective_date,
            kind,value,Evidence(identifier,locator),origin)
        movements.append(movement);plan['movements'].append(plain(movement)|dict(lane='debit',description=row.description,
            category=row.category,reference=row.reference))
        by_locator[(row.page,row.line)]=movement
    existing=[]
    import json
    for stored, in book.db.execute('SELECT b.plan_json FROM book_batches b JOIN book_periods p USING(document_id) WHERE p.account=?', (account,)):
        try: existing.extend(json.loads(stored).get('term_snapshots',[]))
        except (TypeError,ValueError): continue
    def decimal_matches(value, expected):
        try: return Decimal(str(value))==expected
        except (InvalidOperation, TypeError, ValueError): return False

    proposals=[]
    candidates=[]
    for returned in (row for row in preview.rows if row.category=='principal_return'):
        by_key={}
        for item in existing:
            key=item.get('snapshot_key')
            if key and item.get('terms_effective_to')==str(returned.effective_date):
                by_key.setdefault(key,[]).append(item)
        old=[]
        contradictory=False
        for key,observations in by_key.items():
            if not any(item.get('unit')=='MXN' and decimal_matches(item.get('principal'),returned.deposit)
                       for item in observations):
                continue
            # La identidad es estable por contrato: una observación posterior contradictoria
            # invalida la anterior, aunque la anterior publicara solo principal.
            try: principals={Decimal(str(item.get('principal'))) for item in observations}
            except (InvalidOperation, TypeError, ValueError): principals=set()
            forms={item.get('maturity_amount_form') for item in observations}
            units={item.get('unit') for item in observations}
            if len(principals)!=1 or forms!={'principal_only'} or units!={'MXN'}:
                contradictory=True
                continue
            old.append(max(observations,key=lambda item:str(item.get('as_of') or '')))
        if contradictory: continue
        old=[item for item in old if decimal_matches(item.get('principal'),returned.deposit)]
        opened=[row for row in preview.rows if row.category=='term_opening' and row.effective_date==returned.effective_date
                and row.withdrawal==returned.deposit]
        new=[contract for contract in preview.contracts if contract.opened==returned.effective_date
             and contract.principal==returned.deposit and contract.maturity_amount_form=='principal_only']
        if len(old)!=1 or len(opened)!=1 or len(new)!=1: continue
        candidates.append((returned,old[0],opened[0],new[0]))

    # Una devolución, un contrato previo, una apertura y un contrato nuevo solo pueden
    # participar en una propuesta. Los grupos ambiguos permanecen sin vincular.
    usage=Counter()
    for returned,old_snapshot,opening,new_contract in candidates:
        usage[('previous',old_snapshot.get('snapshot_key'))]+=1
        usage[('return',returned.page,returned.line)]+=1
        usage[('opening',opening.page,opening.line)]+=1
        usage[('next',new_contract.snapshot_key)]+=1
    for returned,old_snapshot,opening,new_contract in candidates:
        if any(usage[key]!=1 for key in (
            ('previous',old_snapshot.get('snapshot_key')),
            ('return',returned.page,returned.line),
            ('opening',opening.page,opening.line),
            ('next',new_contract.snapshot_key),
        )):
            continue
        proposal=dict(previous_snapshot_key=old_snapshot.get('snapshot_key'),previous_document_id=old_snapshot.get('source_document'),
            previous_locator=old_snapshot.get('source_locator'),next_snapshot_key=new_contract.snapshot_key,
            effective_date=str(returned.effective_date),principal=str(returned.deposit),unit='MXN',
            principal_return=dict(document_id=identifier,page=returned.page,line=returned.line,reference=returned.reference),
            new_opening=dict(document_id=identifier,page=opening.page,line=opening.line,reference=opening.reference),
            previous_contract=dict(opened=old_snapshot.get('opened'),maturity=old_snapshot.get('maturity'),principal=old_snapshot.get('principal')),
            next_contract=dict(opened=str(new_contract.opened),maturity=str(new_contract.maturity),principal=str(new_contract.principal)),
            rule='vencimiento anterior solo principal == devolución == nueva apertura del mismo día; sin asignar intereses/ISR')
        proposal['proposal_id']=_hash(['supertasas-reinvestment',proposal]);proposal['status']='candidate_requires_review'
        proposals.append(proposal)
    plan['reinvestment_proposals']=proposals
    known={item['proposal_id'] for item in proposals}
    if set(selected)-known: plan['issues'].append('La reinversión seleccionada ya no coincide con las propuestas SuperTasas vigentes.')
    plan['operation_review']={'supertasas_reinvestment_ids':selected}
    for proposal in proposals:
        if proposal['proposal_id'] not in selected: continue
        a=proposal['principal_return'];b=proposal['new_opening']
        principal_move=by_locator.get((a['page'],a['line']));opening_move=by_locator.get((b['page'],b['line']))
        if not principal_move or not opening_move or principal_move.amount!=opening_move.amount or principal_move.effective_date!=opening_move.effective_date:
            plan['issues'].append('La evidencia de devolución y apertura cambió o no coincide exactamente; reinversión pendiente.')
            continue
        for original in (principal_move,opening_move):
            index=next(i for i,item in enumerate(movements) if item.id==original.id)
            linked=replace(original,origin=Origin.REINVESTMENT,transfer_id=proposal['proposal_id'])
            movements[index]=linked
            entry=next(item for item in plan['movements'] if item['id']==original.id)
            entry.update(origin=linked.origin.value,transfer_id=linked.transfer_id)
        proposal.update(status='confirmed_in_plan',transfer_id=proposal['proposal_id'])
        for snapshot in plan['term_snapshots']:
            if snapshot.get('snapshot_key')==proposal['next_snapshot_key']:
                snapshot['reinvested_amount']=proposal['principal']
                snapshot['reinvestment_status']='confirmed_principal_only'
                snapshot['reinvestment_evidence']=[a,b]
                snapshot['reinvestment_transfer_id']=proposal['proposal_id']
        plan['transfers'].append(dict(id=proposal['proposal_id'],source=principal_move.id,destination=opening_move.id,
            effective_date=proposal['effective_date'],principal=proposal['principal'],unit='MXN',
            evidence=[a,b],previous_contract=proposal['previous_contract'],next_contract=proposal['next_contract']))
    zero=Movement(movement_id('supertasas',account,'document:'+identifier+':isr-summary'),account,'MXN',preview.period_end,
        Kind.WITHHOLDING,summary.retention,Evidence(identifier,'resumen a la vista: retención ISR cero'))
    movements.append(zero);plan['movements'].append(plain(zero)|dict(lane='debit',description='ISR cero publicado, cuenta a la vista'))
    for label,reported,calculated in (
        ('Cierre',summary.final,_sum((summary.initial,*(m.signed_amount for m in movements)))),
        ('Abonos',summary.deposits,_sum(m.amount for m in movements if m.kind in (Kind.CONTRIBUTION,Kind.INTEREST))),
        ('Cargos',summary.withdrawals,_sum(m.amount for m in movements if m.kind==Kind.WITHDRAWAL)),
        ('Interés bruto a la vista',summary.gross_interest,_sum(m.amount for m in movements if m.kind==Kind.INTEREST))):
        if reported!=calculated:plan['issues'].append(label+' SuperTasas no coincide tras normalizar; no se ajusta.')
    plan['issues']=list(dict.fromkeys(plan['issues']))
    if not plan['issues']:plan.update(status='ready',can_confirm=True)
    plan['state_hash']=book._state_hash();plan['plan_hash']=_hash(plan)
    return plan,tuple(movements)
