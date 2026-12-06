"""Plata: dos productos, cashback y retenciones de filas sin doble conteo global."""
from .book import _hash
from .intake import plain
from .ledger import Evidence, Kind, Movement, Origin, _sum
from .plata import PlataReader, money
from .readers import fold
from .storage import movement_id
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import re


def _ocr_summary_blocks(lines):
    headers=[]
    for index,line in enumerate(lines):
        text=line.get('text','')
        match=re.match(r'^\s*(Plata Cuenta|Ahorro Flexible)\s+CLABE:\s*(\d{18})\s*$',text,re.I)
        if match:
            lane='debit' if fold(match[1])=='plata cuenta' else 'investments'
            fingerprint=sha256(('plata-clabe:'+match[2]).encode()).hexdigest()
            headers.append((index,lane,fingerprint))
    summaries={}
    boundaries={'total','comportamiento','variacion de saldo mensual'}
    for position,(start,lane,fingerprint) in enumerate(headers):
        end=len(lines)
        for index in range(start+1,len(lines)):
            text=fold(lines[index].get('text','')).strip()
            if text in boundaries or text.startswith('movimientos de '):
                end=index;break
            if any(next_start==index for next_start,_,_ in headers):
                end=index;break
        summaries.setdefault((lane,fingerprint),[]).append((start+1,end))
    totals=[index for index,line in enumerate(lines) if fold(line.get('text','')).strip()=='total']
    total_blocks=[]
    for start in totals:
        end=len(lines)
        for index in range(start+1,len(lines)):
            text=fold(lines[index].get('text','')).strip()
            if text in {'comportamiento','variacion de saldo mensual'} or text.startswith('movimientos de '):
                end=index;break
            if any(header_index==index for header_index,_,_ in headers):
                end=index;break
        total_blocks.append((start+1,end))
    return summaries,total_blocks


def _ocr_summary_citations(lines,span,summary,*,aggregate=False):
    if span is None:return {},['No se encontró el bloque OCR del resumen.']
    start,end=span;citations={};issues=[]
    def cite(label,expected,kind='money',required=True):
        if expected is None:
            if required:issues.append('Campo OCR '+label+' sin importe verificable.')
            return
        matches=[];malformed=False
        for index in range(start,end):
            line=lines[index];text=line.get('text','')
            if fold(text).strip().startswith(fold(label)):
                if kind=='money':
                    amounts=re.findall(r'[−-]?\s*\$\s*(?:\d{1,3}(?:,\d{3})+|\d+)\.\d{2}',text)
                    parsed=[money(raw) for raw in amounts]
                    if len(parsed)!=1:malformed=True
                    else:matches.append((index,line,parsed[0]))
                else:
                    rates=re.findall(r'([\d]+(?:\.[\d]+)?)\s*%',text)
                    parsed=[Decimal(raw) for raw in rates]
                    if len(parsed)!=1:malformed=True
                    else:matches.append((index,line,parsed[0]))
        values={value for _,_,value in matches}
        if not matches or malformed or values!={expected}:
            if required or matches:issues.append('Cita OCR ausente o ambigua para '+label+'.')
            return
        index,line,_=matches[0]
        page_number=line.get('page_number',1)
        line_number=sum(1 for candidate in lines[:index+1] if candidate.get('page_number',1)==page_number)
        citations[label]=dict(line=line_number,id=line.get('id'),text=line.get('text'),
            confidence=line.get('confidence'),box=line.get('box'),page_number=line.get('page_number',1))
    for label,field in (
        ('Saldo anterior','initial'),('Saldo final','final'),('Depósitos y rendimientos','deposits_and_income'),
        ('Retiros','withdrawals_printed'),('Comisiones','commissions_printed'),('IVA retenido','vat_withheld_printed'),
        ('ISR retenido','isr_withheld_printed'),('Otros cargos','other_charges_printed'),
        ('Rendimientos','gross_income_reported')):
        value=getattr(summary,field)
        required=field not in ('other_charges_printed','gross_income_reported') or (field=='gross_income_reported' and not aggregate)
        cite(label,value,required=required)
    for label,field,required in (
        ('Tasa bruta de interés','annual_rate_reported',False),
        ('Saldo promedio mensual','average_balance_reported',False),
        ('GAT nominal','gat_nominal_reported',False),('GAT real','gat_real_reported',False)):
        value=getattr(summary,field)
        if value is not None:cite(label,value,kind='percent' if field!='average_balance_reported' else 'money')
        elif required:issues.append('Falta cita OCR de '+label+'.')
    return citations,issues


def prepare(book,doc,content):
    identifier=doc['id']
    plan=dict(document_id=identifier,institution='plata',revision=doc['revision'],status='blocked',can_confirm=False,
              issues=[],warnings=[],periods=[],movements=[],transfers=[],transfer_candidates=[],documentary_summaries=[])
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
        try:page_count=int(source.get('page_count',1))
        except (TypeError,ValueError):page_count=0
        if not 1<=page_count<=20:
            plan['issues'].append('Cantidad de páginas OCR Plata ausente o fuera de rango.')
            return plan,()
        plan['ocr_evidence']={'original_id':doc['id'],'image_format':source.get('image_format'),
            'original_size':source.get('original_size'),'working_size':source.get('working_size'),
            'orientation_applied':source.get('orientation_applied'),'languages':source.get('languages'),
            'page_count':source.get('page_count',1),'issues':source.get('issues',[]),'lines':ocr_lines}
        ocr_page_lines=[[] for _ in range(page_count)]
        for line in ocr_lines:
            try:page_number=int(line.get('page_number',1))
            except (TypeError,ValueError):
                plan['issues'].append('Página OCR inválida en la imagen Plata.')
                continue
            if not 1<=page_number<=page_count:
                plan['issues'].append('Página OCR fuera de rango en la imagen Plata.')
                continue
            ocr_page_lines[page_number-1].append(line)
        if any('Página OCR' in issue for issue in plan['issues']):return plan,()
        for page_index,page_lines in enumerate(ocr_page_lines,1):
            if not page_lines:
                plan['issues'].append(f'No hay líneas OCR verificables en página {page_index} de Plata.')
        if plan['issues']:return plan,()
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
            page_texts=['\n'.join(line.get('text','') for line in page) for page in ocr_page_lines]
            preview=PlataReader().read_pages(page_texts,doc['id'],ocr=True)
        else:preview=PlataReader().read_pdf(content)
    except ValueError as error:
        plan['issues'].append(str(error));return plan,()
    ocr_by_line={};ocr_summary_spans={};ocr_total_spans=[]
    if is_image:
        ocr_by_line={(page_number,line_number):line
            for page_number,page in enumerate(ocr_page_lines,1)
            for line_number,line in enumerate(page,1)}
        ocr_summary_spans,ocr_total_spans=_ocr_summary_blocks(ocr_lines)
        if len(ocr_total_spans)!=1:
            plan['issues'].append('Total Plata requiere un bloque OCR único y revisable.')
        else:
            plan['aggregate_ocr_evidence'],citation_issues=_ocr_summary_citations(
                ocr_lines,ocr_total_spans[0],preview.aggregate,aggregate=True)
            plan['issues'].extend('Total Plata: '+issue for issue in citation_issues)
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
    movements=[];terms={};unpaired_transfer_rows=[]
    all_products=(preview.debit,*preview.investment_accounts)
    for product in all_products:
        lane=product.lane
        summary=product.summary
        plan['issues'].extend(product.issues+product.timing_issues)
        plan['warnings'].extend(product.warnings)
        if any(a.posting_date>b.posting_date for a,b in zip(product.rows,product.rows[1:])):
            plan['issues'].append('Fechas de cargo Plata no cronológicas en '+lane+'.')
        account='plata:'+product.account_fingerprint
        product_name='Plata Cuenta' if lane=='debit' else 'Ahorro Flexible'
        plan['warnings'].extend(product_name+' '+product.account_fingerprint[:12]+': '+warning
            for warning in summary.warnings)
        summary_citations={}
        if is_image:
            spans=ocr_summary_spans.get((lane,product.account_fingerprint),[])
            if len(spans)!=1:
                plan['issues'].append('Resumen OCR ausente o repetido para '+product_name+' '+product.account_fingerprint[:12]+'.')
            else:
                summary_citations,citation_issues=_ocr_summary_citations(ocr_lines,spans[0],summary)
                plan['issues'].extend(product_name+' '+product.account_fingerprint[:12]+': '+issue for issue in citation_issues)
        plan['documentary_summaries'].append(dict(
            product=product_name,
            period=f'{preview.period_start} → {preview.period_end}',
            opening_balance_reported=str(summary.initial),
            closing_balance_reported=str(summary.final),
            gross_income_reported=str(summary.gross_income_reported) if summary.gross_income_reported is not None else None,
            annual_rate_reported=str(summary.annual_rate_reported) if summary.annual_rate_reported is not None else None,
            isr_withheld_reported=str(summary.isr_withheld_printed),
            status='pending_review',
            evidence_locator=f'página {product.summary_page}: resumen publicado' if product.summary_page else 'resumen del original'))
        period=dict(document_id=identifier,institution='plata',lane=lane,account=account,
            account_fingerprint=product.account_fingerprint,product_name=product_name,unit='MXN',start=str(preview.period_start),
            end=str(preview.period_end),initial=str(summary.initial),final=str(summary.final))
        if is_image:period['ocr_summary_evidence']=summary_citations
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
                    # Preserve this signed leg for exact balance reconciliation.
                    # Ownership and the counterpart are reviewed after import;
                    # dates/amounts alone must never create an automatic link.
                    unpaired_transfer_rows.append(locator)
            elif row.category not in ('spei_in','spei_out'):
                # Se conserva el efecto firmado para conciliar saldo, sin
                # adjudicar origen externo ni reinterpretar el concepto.
                origin=Origin.UNKNOWN
            if row.amount==0 and kind!=Kind.WITHHOLDING:
                plan['issues'].append('Importe cero Plata sin tipo admitido: '+locator);continue
            movement=Movement(movement_id('plata',account,'document:'+identifier+':'+locator),account,'MXN',
                row.posting_date,kind,row.amount.copy_abs(),Evidence(identifier,locator),origin,transfer)
            movements.append(movement)
            movement_plan=plain(movement)|dict(institution='plata',lane=lane,account_fingerprint=product.account_fingerprint,
                product_name=product_name,description=row.description,category=row.category,
                operation_date=str(row.operation_date),posting_date=str(row.posting_date),reference=row.reference,
                outside_period=row.outside_period,operation_date_outside_period=row.operation_date_outside_period)
            if is_image:
                line=ocr_by_line.get((row.page,row.line))
                if line is None:
                    plan['issues'].append('Falta vínculo entre movimiento Plata y línea OCR '+locator+'.')
                else:movement_plan['ocr_evidence']={key:line.get(key) for key in ('id','text','confidence','box','page_number')}
            plan['movements'].append(movement_plan)
        if not any(m.kind==Kind.WITHHOLDING and m.account==account for m in movements):
            if summary.isr_withheld_printed==0:
                zero=Movement(movement_id('plata',account,'document:'+identifier+':isr-summary'),account,'MXN',
                    preview.period_end,Kind.WITHHOLDING,summary.isr_withheld_printed.copy_abs(),
                    Evidence(identifier,'resumen '+lane+' cuenta '+product.account_fingerprint[:12]+': ISR retenido'))
                movements.append(zero);zero_plan=plain(zero)|dict(lane=lane,description='ISR cero publicado en resumen')
                if is_image:
                    source_line=summary_citations.get('ISR retenido')
                    if source_line:zero_plan['ocr_evidence']=source_line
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
    if unpaired_transfer_rows:
        plan['warnings'].append(
            f'{len(unpaired_transfer_rows)} pata(s) de traspaso quedan sin vínculo y con origen pendiente. '
            'Después de importar, selecciona ambas evidencias en Traspasos entre tus cuentas y confirma propiedad.'
        )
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

