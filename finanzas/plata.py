"""Plata: two products, cashback provenance and explicit post-cutoff bookings."""
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
import re
from .readers import ReaderError,fold,periods,parse_date
from .ledger import _sum

_MONEY=r'[−-]?\s*\$\s*(?:\d{1,3}(?:,\d{3})+|\d+)\.\d{2}'
_DATE=r'\d{2}\s+\w{3}\s+\d{4}'
_OCR_ROW=re.compile(r'^\s*('+_DATE+r')\s+('+_DATE+r')\s+(.+?)\s+([A-Z]{3})\s+(\d+\.\d+)\s+(\S+)\s+(.*?)\s*$')
_PDF_ROW=re.compile(r'^\s*('+_DATE+r')\s+('+_DATE+r')\s+(.+?)\s{2,}([A-Z]{3})\s+(\d+\.\d+)\s+(\S+)\s+(.*?)\s*$')


def money(raw):return Decimal(re.sub(r'[\s$,]','',raw).replace('−','-'))


def take(text,label,*,optional=False):
    found=re.findall(r'^\s*'+re.escape(label)+r'\s+('+_MONEY+r')',text,re.M)
    if not found and optional:return None
    if len(found)!=1:raise ReaderError('Campo Plata ausente/ambiguo: '+label)
    return money(found[0])


@dataclass(frozen=True)
class PlataSummary:
    initial: Decimal
    final: Decimal
    deposits_and_income: Decimal
    withdrawals_printed: Decimal
    commissions_printed: Decimal
    vat_withheld_printed: Decimal
    other_charges_printed: Decimal | None
    isr_withheld_printed: Decimal
    gross_income_reported: Decimal | None
    annual_rate_reported: Decimal | None
    average_balance_reported: Decimal | None = None
    gat_nominal_reported: Decimal | None = None
    gat_real_reported: Decimal | None = None
    issues: tuple[str,...] = ()
    warnings: tuple[str,...] = ()


@dataclass(frozen=True)
class PlataMovement:
    evidence_id: str
    operation_date: date
    posting_date: date
    description: str
    currency: str
    exchange_rate: Decimal
    reference: str | None
    amount: Decimal
    category: str
    outside_period: bool
    operation_date_outside_period: bool
    page: int
    line: int


@dataclass(frozen=True)
class PlataProduct:
    lane: str
    account_fingerprint: str
    summary: PlataSummary
    rows: tuple[PlataMovement,...]
    issues: tuple[str,...]
    timing_issues: tuple[str,...]
    summary_page: int | None = None
    warnings: tuple[str,...] = ()


@dataclass(frozen=True)
class PlataTransferCandidate:
    source_evidence: str
    destination_evidence: str
    amount: Decimal
    cashback_origin_candidate: str | None
    status: str = 'candidate_requires_review'


@dataclass(frozen=True)
class PlataPreview:
    document_id: str
    period_start: date
    period_end: date
    relationship_fingerprint: str
    debit: PlataProduct
    investments: PlataProduct
    investment_accounts: tuple[PlataProduct,...]
    aggregate: PlataSummary
    aggregate_isr_basis: str
    aggregate_issues: tuple[str,...]
    transfer_candidates: tuple[PlataTransferCandidate,...]
    annex_pages: tuple[int,...]
    lane: str

    @property
    def product(self):return self.debit if self.lane=='debit' else self.investments
    @property
    def lane_products(self):return (self.debit,) if self.lane=='debit' else self.investment_accounts
    @property
    def account_fingerprint(self):return self.product.account_fingerprint
    @property
    def summary(self):return self.product.summary
    @property
    def entries(self):return self.rows
    @property
    def rows(self):return tuple(row for product in self.lane_products for row in product.rows)
    @property
    def issues(self):return tuple(issue for product in self.lane_products for issue in product.issues)+self.aggregate_issues
    @property
    def composition_issues(self):return self.aggregate_issues
    @property
    def detail_issues(self):return tuple(issue for product in self.lane_products for issue in product.timing_issues)
    @property
    def warnings(self):return tuple(warning for product in self.lane_products for warning in (*product.summary.warnings,*product.warnings))
    @property
    def summary_reconciled(self):return not self.issues
    @property
    def detail_reconciled(self):return not self.issues and not self.detail_issues
    @property
    def reconciled(self):return self.detail_reconciled
    @property
    def ready_to_import(self):return False


def summary(text,*,aggregate=False):
    rate=re.findall(r'Tasa bruta de interés\s+([\d.]+)%',text,re.M)
    parsed_rates=[Decimal(value) for value in rate]
    issues=[];warnings=[]
    rate_value=parsed_rates[0] if parsed_rates and len(set(parsed_rates))==1 else None
    if len(set(parsed_rates))>1 or (not aggregate and not parsed_rates):
        warnings.append('Tasa Plata ausente/ambigua; no se calcula una estimación.')
    income=re.findall(r'(?<!\w)Rendimientos\s+('+_MONEY+r')',text)
    parsed_income=[money(value) for value in income]
    income_value=parsed_income[0] if parsed_income and len(set(parsed_income))==1 else None
    if len(set(parsed_income))>1 or (not aggregate and not parsed_income):
        issues.append('Rendimiento Plata ausente/ambiguo')
    def optional_money(label):
        found=re.findall(re.escape(label)+r'\s+('+_MONEY+r')',text)
        if len(found)>1:raise ReaderError('Campo Plata repetido: '+label)
        return money(found[0]) if found else None
    def percent(label):
        found=re.findall(re.escape(label)+r'\s+([\d.]+)%',text)
        if len(found)>1:raise ReaderError('Porcentaje Plata repetido: '+label)
        return Decimal(found[0]) if found else None
    return PlataSummary(take(text,'Saldo anterior'),take(text,'Saldo final'),take(text,'Depósitos y rendimientos'),
        take(text,'Retiros'),take(text,'Comisiones'),take(text,'IVA retenido'),take(text,'Otros cargos',optional=True),
        take(text,'ISR retenido'),income_value,rate_value,
        optional_money("Saldo promedio mensual"),percent("GAT nominal"),percent("GAT real"),tuple(issues),tuple(warnings))


def classify(description,amount):
    c=fold(description)
    # Plata publica comisiones e IVA por separado. Aceptar solo filas que
    # identifiquen inequívocamente un componente; no dividir filas combinadas.
    has_commission=bool(re.search(r'\bcomision(?:es)?\b',c))
    has_vat=bool(re.search(r'\biva\b',c))
    if amount<0 and has_commission and not has_vat:return 'commission'
    if amount<0 and has_vat and not has_commission:return 'vat_paid'
    if c=='cashback' and amount>0:return 'cashback_contribution'
    if c=='transferencia entre cuentas propias' and amount<0:return 'own_transfer_out'
    if c=='deposito desde cuenta propia' and amount>0:return 'own_transfer_in'
    if c=='pago por transferencia spei':return 'spei_in' if amount>0 else 'spei_out'
    if c=='impuestos retenidos (isr)' and amount<=0:return 'isr_withholding'
    if c=='rendimientos' and amount>0:return 'interest_received'
    return 'unmapped'


class PlataReader:
    def __init__(self,lane='investments'):
        if lane not in ('debit','investments'):raise ReaderError('Vista Plata desconocida')
        self.lane=lane

    def read_image(self,content,*,engine=None):
        from .imaging import LocalOcr,StatementImagePreview
        from .readers import fold
        evidence=(engine or LocalOcr()).read(content)
        issues=list(evidence.issues);preview=None
        try:page_count=int(getattr(evidence,'page_count',1))
        except (TypeError,ValueError):page_count=0
        if not 1<=page_count<=20:
            issues.append('Cantidad de páginas OCR Plata ausente o fuera de rango.')
            page_count=1
        pages=[[] for _ in range(page_count)]
        for line in evidence.lines:
            try:page_number=int(getattr(line,'page_number',1))
            except (TypeError,ValueError):
                issues.append('Página OCR inválida en la imagen Plata.')
                continue
            if not 1<=page_number<=page_count:
                issues.append('Página OCR fuera de rango en la imagen Plata.')
                continue
            pages[page_number-1].append(line.text)
        page_texts=['\n'.join(lines) for lines in pages]
        text='\n'.join(page_texts)
        identity=bool(re.search(r'banco plata',fold(text)))
        if not identity:
            issues.append('Identidad Plata ausente o no reconocida en la imagen.')
        elif not any('Página OCR' in issue for issue in issues):
            try:preview=self.read_pages(page_texts,evidence.document_id,ocr=True)
            except ValueError as error:issues.append(str(error))
        if preview is not None:issues.extend(preview.issues+preview.detail_issues)
        issues.append('Revisa la imagen original y cada línea OCR; confirmar requiere conciliación completa.')
        return StatementImagePreview('plata',self.lane,evidence,identity,preview,tuple(dict.fromkeys(issues)))

    def read_pdf(self,content):
        from pypdf import PdfReader
        from pypdf.errors import PyPdfError
        try:
            pdf=PdfReader(BytesIO(content))
            if pdf.is_encrypted:raise ReaderError('PDF Plata cifrado')
            pages=tuple(p.extract_text(extraction_mode='layout') or '' for p in pdf.pages)
        except PyPdfError as e:raise ReaderError('PDF Plata no legible') from e
        return self.read_pages(pages,sha256(content).hexdigest())

    def read_pages(self,pages,identifier,*,ocr=False):
        pages=tuple(pages);text='\n'.join(pages)
        if 'banco plata' not in fold(text):raise ReaderError('Identidad Plata ausente')
        ranges=periods(text);accounts=set(re.findall(r'No\.\s*de Cuenta:\s*(\d+)',text))
        if len(ranges)!=1 or len(accounts)!=1:raise ReaderError('Relación/período Plata ausente o ambiguo')
        start,end=ranges[0];relationship=sha256(('plata:'+accounts.pop()).encode()).hexdigest()
        summaries={'debit':{},'investments':{}};summary_pages={};aggregate=None;annex=[]
        for pno,page in enumerate(pages,1):
            if 'comprobante fiscal' in fold(page):annex.append(pno);continue
            for lane,title in [('debit','Plata Cuenta'),('investments','Ahorro Flexible')]:
                for head in re.finditer(r'^\s*'+title+r'\s+CLABE:\s*(\d{18})\s*$',page,re.M):
                    body=page[head.end():]
                    boundary=re.search(r'^\s*(?:Total\s*$|Comportamiento\b|Variación de saldo mensual\b|(?:Plata Cuenta|Ahorro Flexible)\s+CLABE:)',body,re.M|re.I)
                    product_summary=summary(body[:boundary.start()] if boundary else body)
                    if head[1] in summaries[lane]:
                        existing=summaries[lane][head[1]]
                        if existing!=product_summary:
                            if replace(existing,annual_rate_reported=None,warnings=())!=replace(
                                product_summary,annual_rate_reported=None,warnings=()):
                                raise ReaderError('Resumen Plata repetido con datos contradictorios para la misma cuenta')
                            summaries[lane][head[1]]=replace(existing,annual_rate_reported=None,
                                warnings=tuple(dict.fromkeys((*existing.warnings,*product_summary.warnings,
                                    'Tasa Plata ausente/ambigua; no se calcula una estimación.'))))
                        continue
                    summaries[lane][head[1]]=product_summary
                    summary_pages[(lane,head[1])]=pno
        total_sections=[]
        for pno,page in enumerate(pages,1):
            if pno in annex:continue
            for total in re.finditer(r'^\s*Total\s*$',page,re.M):
                body=page[total.end():]
                boundary=re.search(r'^\s*(?:Comportamiento\b|Variación de saldo mensual\b|Movimientos de (?:Plata Cuenta|Ahorro Flexible)\b)',body,re.M|re.I)
                total_sections.append(body[:boundary.start()] if boundary else body)
        if len(total_sections)>1:raise ReaderError('Total Plata repetido')
        if total_sections:aggregate=summary(total_sections[0],aggregate=True)
        if not summaries['debit'] or not summaries['investments'] or aggregate is None:raise ReaderError('Faltan las dos vistas o total Plata')
        if len(summaries['debit'])!=1:raise ReaderError('Varias cuentas Plata Cuenta en un documento requieren revisión por CLABE')
        clabes={(lane,clabe) for lane,accounts_by_clabe in summaries.items() for clabe in accounts_by_clabe}
        if len({clabe for _,clabe in clabes})!=len(clabes):raise ReaderError('CLABE compartida inesperada entre productos Plata')
        rows={key:[] for key in clabes};movement_sections=set();section=None;current=None;desc_start=None;desc_end=None
        def finish():
            nonlocal current
            if current is None:return
            op,post,desc,unit,fx,ref,chunks,page,line=current
            printed=' '.join(chunks).strip()
            if not re.fullmatch(_MONEY,printed):raise ReaderError('Importe/signo Plata ausente o ambiguo')
            amount=money(printed);description=' '.join(desc)
            outside=not(start<=post<=end)
            operation_outside=not(start<=op<=end)
            rows[section].append(PlataMovement(sha256(f'{identifier}:{page}:{line}'.encode()).hexdigest(),op,post,description,
                unit,fx,None if ref in ('—','–','-') else ref,amount,classify(description,amount),outside,operation_outside,page,line))
            current=None
        for pno,page in enumerate(pages,1):
            if pno in annex:finish();section=None;continue
            for lno,line in enumerate(page.splitlines(),1):
                c=fold(line)
                if c.startswith(('unicamente estan garantizados','banco plata, s.a.')):finish();section=None;continue
                heading=re.match(r'^\s*Movimientos de (Plata Cuenta|Ahorro Flexible)\s+CLABE:\s*(\d{18})\s*$',line)
                if heading:
                    finish();lane='debit' if heading[1]=='Plata Cuenta' else 'investments'
                    section=(lane,heading[2])
                    if section not in rows:raise ReaderError('La CLABE de movimientos Plata no tiene resumen de esa cuenta')
                    movement_sections.add(section)
                    continue
                if section is None:continue
                if 'fecha de operacion' in c and 'fecha de cargo' in c and 'descripcion' in c:
                    desc_start=line.index('Descripción');desc_end=line.index('Moneda');continue
                m=(_OCR_ROW if ocr else _PDF_ROW).match(line)
                if m:
                    finish()
                    current=(parse_date(m[1]),parse_date(m[2]),[m[3].strip()],m[4],Decimal(m[5]),m[6],[m[7].strip()],pno,lno)
                    continue
                if re.fullmatch(r'\s*'+_DATE+r'\s+[—–-]\s+'+_DATE+r'\s+\(\d+ días\)\s+No\. de Cuenta:\s*',line):continue
                if re.match(r'^\s*'+_DATE+r'\s+',line):raise ReaderError('Fila fechada Plata con columnas no reconocidas')
                # Header/footer of a continuation page is not part of a movement.
                if not line.strip() or c.startswith(('periodo','pagina','no. de cuenta:')) or re.fullmatch(r'\d+',c):continue
                if current is not None:
                    if ocr:
                        matches=list(re.finditer(_MONEY,line))
                        if len(matches)>1:raise ReaderError('Continuación OCR con varios importes Plata')
                        fragment=line[:matches[0].start()].strip() if matches else line.strip()
                        if fragment:current[2].append(fragment)
                        if matches:current[6].append(matches[0][0])
                        continue
                    if desc_start is None or desc_end is None:raise ReaderError('Columnas Plata no reconocidas')
                    money_matches=list(re.finditer(_MONEY,line))
                    description=line[max(0,desc_start-3):max(0,desc_end-2)].strip()
                    if description:current[2].append(description)
                    if len(money_matches)>1:raise ReaderError('Continuación con varios importes Plata')
                    if money_matches:current[6].append(money_matches[0][0])
            # Keep an unfinished multi-line movement until next row or section.
        finish()
        empty_products=set(rows)-movement_sections
        def explicitly_empty(product_summary):
            zeros=(product_summary.deposits_and_income,product_summary.withdrawals_printed,
                product_summary.commissions_printed,product_summary.vat_withheld_printed,
                product_summary.other_charges_printed,product_summary.isr_withheld_printed,
                product_summary.gross_income_reported)
            return product_summary.initial==product_summary.final and all(value==0 for value in zeros)
        for lane,clabe in empty_products:
            if not explicitly_empty(summaries[lane][clabe]):
                raise ReaderError('Faltan movimientos completos para una o más cuentas Plata; revisión por CLABE pendiente')
        products={'debit':{},'investments':{}}
        for lane,accounts_by_clabe in summaries.items():
          for clabe,s in accounts_by_clabe.items():
            rr=tuple(rows[(lane,clabe)]);issues=list(s.issues);timing=[];warnings=[]
            if (lane,clabe) in empty_products:
                warnings.append('Sección de movimientos ausente; el resumen publica todos los flujos en cero y saldo inicial igual al final.')
            def check(label,a,b):
                if a!=b:issues.append(label)
            incoming=_sum(r.amount for r in rr if r.amount>0);outgoing=_sum(r.amount for r in rr if r.amount<0)
            check('Depósitos/rendimientos Plata no coinciden con detalle',s.deposits_and_income,incoming)
            check('Saldo Plata no concilia con filas publicadas',s.final,_sum((s.initial,incoming,outgoing)))
            check('Rendimiento Plata no coincide con resumen',s.gross_income_reported,_sum(r.amount for r in rr if r.category=='interest_received'))
            check('ISR Plata no coincide con detalle',-abs(s.isr_withheld_printed),_sum(r.amount for r in rr if r.category=='isr_withholding'))
            if any(r.category=='unmapped' for r in rr):warnings.append('Hay conceptos sin clasificación; se conservarán como movimientos de origen desconocido y no se contarán como capital externo.')
            if any(r.currency!='MXN' or r.exchange_rate!=1 for r in rr):issues.append('Moneda/tipo de cambio Plata requiere mapeo específico')
            if any(r.outside_period for r in rr):timing.append('Hay fechas de cargo fuera del período; el documento permanece pendiente.')
            if any(r.operation_date_outside_period and not r.outside_period for r in rr):
                warnings.append('Hay operaciones fuera del período con fecha de cargo dentro; se conserva la operación original y el cargo determina el período efectivo.')
            if any(r.operation_date>end and not r.outside_period for r in rr):
                timing.append('Hay operación posterior al período aunque el cargo esté dentro; requiere revisión.')
            if any(a.operation_date>b.operation_date for a,b in zip(rr,rr[1:])):timing.append('Orden de operaciones Plata no cronológico')
            # Test only the fields actually printed for this product.
            if s.other_charges_printed is not None:
                equation=_sum((s.initial,s.deposits_and_income,s.other_charges_printed,-abs(s.withdrawals_printed),
                    -abs(s.commissions_printed),-abs(s.vat_withheld_printed),-abs(s.isr_withheld_printed)))
                check('Ecuación de campos publicados del producto Plata no concilia',s.final,equation)
            products[lane][clabe]=PlataProduct(lane,sha256(('plata-clabe:'+clabe).encode()).hexdigest(),s,rr,
                tuple(dict.fromkeys(issues)),tuple(dict.fromkeys(timing)),summary_pages.get((lane,clabe)),tuple(dict.fromkeys(warnings)))
        agg_issues=list(aggregate.issues)
        all_summaries=[s for lane_summaries in summaries.values() for s in lane_summaries.values()]
        for key in ('initial','final','deposits_and_income'):
            if getattr(aggregate,key)!=_sum(getattr(s,key) for s in all_summaries):agg_issues.append('Total Plata difiere de suma de productos: '+key)
        for key,label in (('commissions_printed','Comisiones'),('vat_withheld_printed','IVA')):
            if abs(getattr(aggregate,key))!=_sum(abs(getattr(s,key)) for s in all_summaries):
                agg_issues.append('Total Plata difiere de suma de productos: '+label)
        if aggregate.isr_withheld_printed!=_sum(s.isr_withheld_printed for s in all_summaries):agg_issues.append('ISR informativo total difiere de productos')
        if aggregate.other_charges_printed is None:
            basis='unexplained';agg_issues.append('Otros cargos del total Plata no publicados; conciliación pendiente')
        else:
            base=_sum((aggregate.initial,aggregate.deposits_and_income,aggregate.other_charges_printed,
                -abs(aggregate.withdrawals_printed),-abs(aggregate.commissions_printed),-abs(aggregate.vat_withheld_printed)))
            with_extra=_sum((base,-abs(aggregate.isr_withheld_printed)))
            if base==aggregate.final and aggregate.isr_withheld_printed==0:basis='indistinguishable_zero_retention'
            elif base==aggregate.final:basis='arithmetic_included_in_other_charges'
            elif with_extra==aggregate.final:basis='additional_to_other_charges'
            else:basis='unexplained';agg_issues.append('Base del total Plata no conciliada; no ajustar ISR')
        transfers=[]
        debit_rows=[r for (lane,_),account_rows in rows.items() if lane=='debit' for r in account_rows]
        investment_rows=[r for (lane,_),account_rows in rows.items() if lane=='investments' for r in account_rows]
        outgoing=[r for r in debit_rows if r.category=='own_transfer_out']
        incoming=[r for r in investment_rows if r.category=='own_transfer_in']
        def match(a,b):return a.operation_date==b.operation_date and a.posting_date==b.posting_date and a.currency==b.currency and a.exchange_rate==b.exchange_rate and -a.amount==b.amount
        for a in outgoing:
            found=[b for b in incoming if match(a,b)]
            if len(found)==1 and sum(match(other,found[0]) for other in outgoing)==1:
                cashback=[r for r in debit_rows if r.category=='cashback_contribution' and r.operation_date==a.operation_date and r.posting_date==a.posting_date and r.amount==-a.amount]
                debit_summary=next(iter(summaries['debit'].values()))
                origin=cashback[0].evidence_id if len(cashback)==1 and len(debit_rows)==2 and debit_summary.initial==0 else None
                transfers.append(PlataTransferCandidate(a.evidence_id,found[0].evidence_id,-a.amount,origin))
        debit_product=next(iter(products['debit'].values()))
        investment_products=tuple(products['investments'].values())
        return PlataPreview(identifier,start,end,relationship,debit_product,investment_products[0],investment_products,aggregate,basis,
            tuple(dict.fromkeys(agg_issues)),tuple(transfers),tuple(annex),self.lane)
