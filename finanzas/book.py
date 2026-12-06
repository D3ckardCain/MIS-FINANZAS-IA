"""Planes revisables y confirmación financiera atómica sobre el ledger.

Los saldos iniciales son anclas documentales, no nuevas aportaciones. Esto
permite incorporar meses fuera de orden sin duplicar aperturas ni inventar
movimientos durante huecos de cobertura.
"""
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import re

from .intake import Inbox, plain
from .ledger import Evidence, Kind, Movement, Origin, _sum
from .openbank import OpenbankDebitReader, OpenbankInvestmentReader, transfer_candidates
from .storage import Store, movement_id


def _hash(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


class FinancialBook:
    def __init__(self, inbox_path):
        self.inbox_path = Path(inbox_path)
        self.store = Store(self.inbox_path.with_name(self.inbox_path.name + '.ledger.sqlite3'))
        self.db = self.store._db
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS book_batches (
                document_id TEXT PRIMARY KEY REFERENCES documents(id),
                source_revision INTEGER NOT NULL, plan_hash TEXT NOT NULL,
                plan_json TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS book_transfer_links (
                transfer_id TEXT PRIMARY KEY, outgoing_id TEXT NOT NULL UNIQUE,
                incoming_id TEXT NOT NULL UNIQUE, plan_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS book_periods (
                document_id TEXT NOT NULL REFERENCES documents(id), lane TEXT NOT NULL,
                account TEXT NOT NULL, unit TEXT NOT NULL, start TEXT NOT NULL, end TEXT NOT NULL,
                initial TEXT NOT NULL, final TEXT NOT NULL,
                PRIMARY KEY(document_id,lane,account)
            );
        ''')
        self._migrate_book_periods_key()

    def _migrate_book_periods_key(self):
        info=self.db.execute('PRAGMA table_info(book_periods)').fetchall()
        primary_key=tuple(row[1] for row in sorted((row for row in info if row[5]),key=lambda row:row[5]))
        expected=('document_id','lane','account')
        if primary_key==expected:return
        self.db.execute('BEGIN IMMEDIATE')
        try:
            self.db.execute('''CREATE TABLE book_periods_new (
                document_id TEXT NOT NULL REFERENCES documents(id), lane TEXT NOT NULL,
                account TEXT NOT NULL, unit TEXT NOT NULL, start TEXT NOT NULL, end TEXT NOT NULL,
                initial TEXT NOT NULL, final TEXT NOT NULL,
                PRIMARY KEY(document_id,lane,account)
            )''')
            self.db.execute('''INSERT INTO book_periods_new
                (document_id,lane,account,unit,start,end,initial,final)
                SELECT document_id,lane,account,unit,start,end,initial,final FROM book_periods''')
            self.db.execute('DROP TABLE book_periods')
            self.db.execute('ALTER TABLE book_periods_new RENAME TO book_periods')
            self.db.execute('COMMIT')
        except Exception:
            self.db.execute('ROLLBACK')
            raise

    def close(self): self.store.close()
    def __enter__(self): return self
    def __exit__(self, *args): self.close()

    def _state_hash(self):
        return _hash(dict(periods=self.db.execute('SELECT * FROM book_periods ORDER BY document_id,lane,account').fetchall(),
            revisions=self.db.execute('SELECT movement_id,version,payload FROM revisions ORDER BY seq').fetchall()))

    def _existing(self, identifier):
        found=self.db.execute('SELECT plan_json FROM book_batches WHERE document_id=?',(identifier,)).fetchone()
        if found:
            plan=json.loads(found[0])
            if plan.get('institution')=='alpaca':
                plan.update(institution='fintual',reader_profile='alpaca',custodian='alpaca',portfolio_unit='USD')
            return plan | dict(status='imported', can_confirm=False)

    def confirmed_plan(self, identifier):
        """Return the immutable confirmed batch for audit without preparing a new review."""
        plan = self._existing(identifier)
        if not plan:
            return None
        return plan | dict(audit_only=True, can_confirm=False, status='imported')

    @staticmethod
    def _vault_product_imported(existing, key):
        if not existing or not key:
            return False
        products=existing.get('vault_products') or []
        if not products and existing.get('product_key'):
            products=[dict(product_key=existing['product_key'])]
        return any(product.get('product_key')==key for product in products)

    @staticmethod
    def _component_imported(existing, key):
        if not existing:
            return False
        if key is None:
            return True
        components=existing.get('components') or []
        keys={item if isinstance(item,str) else item.get('key') for item in components}
        if key in keys:
            return True
        if key.startswith('fondeadora:vault:'):
            return FinancialBook._vault_product_imported(existing,key.removeprefix('fondeadora:'))
        if key=='fondeadora:operational':
            if any(period.get('lane')=='debit' for period in existing.get('periods',[])):
                return True
            return any(move.get('lane')=='debit' for move in existing.get('movements',[]))
        # Preserve document-level idempotency for institutions without component imports.
        return existing.get('institution')!='fondeadora'

    @staticmethod
    def _vault_product_key(doc, content, review):
        if not isinstance(review,dict) or review.get('intent')!='investment_statement':
            return None
        from .fondeadora_vault import _source_lines, product_key, reference_matches
        source=_source_lines(doc,content)
        if not reference_matches(review,source):
            return None
        return product_key(review,source)[1]

    def _requested_component_key(self, doc, content, review):
        if doc['result']['institution']!='fondeadora':
            return None
        if review is not None or doc['result'].get('format')=='image':
            key=self._vault_product_key(doc,content,review)
            return 'fondeadora:'+key if key else 'fondeadora:vault:pending'
        return 'fondeadora:operational'

    def preview(self, identifier, *, currency_confirmation=None, expected_revision=None, password=None, cash_opening_confirmation=None, operation_review=None, fondeadora_investment_review=None):
        with Inbox(self.inbox_path) as inbox:
            doc=inbox.get(identifier)
            if expected_revision is not None and (type(expected_revision) is not int or expected_revision!=doc['revision']):
                raise ValueError('Revisión desactualizada: vuelve a abrir el documento.')
            existing=self._existing(identifier)
            content=inbox.original(identifier)
            component_key=self._requested_component_key(doc,content,fondeadora_investment_review)
            if existing and self._component_imported(existing,component_key):
                if not (component_key and component_key.startswith('fondeadora:vault:') and fondeadora_investment_review):
                    return existing | dict(duplicate=True)
            plan,_=self._plan(doc,content,currency_confirmation=currency_confirmation,password=password,cash_opening_confirmation=cash_opening_confirmation,operation_review=operation_review,fondeadora_investment_review=fondeadora_investment_review)
            return plan

    def _plan(self, doc, content, *, currency_confirmation=None, password=None, cash_opening_confirmation=None, operation_review=None, fondeadora_investment_review=None):
        if doc['result']['institution']=='nu' and doc['result']['format']=='pdf':
            from .book_nu import prepare
            return prepare(self,doc,content,password=password,currency_confirmation=currency_confirmation,operation_review=operation_review)
        if doc['result']['institution']=='cetesdirecto' and doc['result']['format']=='pdf':
            from .book_cetesdirecto import prepare
            return prepare(self,doc,content,password=password)
        if doc['result']['institution']=='yotepresto' and doc['result']['format']=='pdf':
            from .book_yotepresto import prepare
            return prepare(self,doc,content,password=password,currency_confirmation=currency_confirmation,cash_opening_confirmation=cash_opening_confirmation,operation_review=operation_review)
        if doc['result']['institution']=='fintual' and doc['result'].get('reader_profile')=='alpaca' and doc['result']['format']=='pdf':
            from .book_alpaca import prepare
            return prepare(self,doc,content,password=password)
        if doc['result']['institution']=='fintual' and doc['result']['format']=='pdf':
            from .book_fintual import prepare
            return prepare(self,doc,content,password=password)
        if doc['result']['institution']=='doopla' and doc['result']['format']=='pdf':
            from .book_doopla import prepare
            return prepare(self,doc,content,currency_confirmation=currency_confirmation,password=password)
        if doc['result']['institution']=='kapital' and doc['result']['format']=='pdf':
            from .book_kapital import prepare
            return prepare(self,doc,content,currency_confirmation=currency_confirmation,password=password)
        if doc['result']['institution']=='hey' and doc['result']['format'] in ('pdf','image'):
            from .book_hey import prepare
            return prepare(self,doc,content,currency_confirmation=currency_confirmation,password=password,operation_review=operation_review)
        if doc['result']['institution']=='supertasas' and doc['result']['format']=='pdf':
            from .book_supertasas import prepare
            return prepare(self,doc,content,currency_confirmation=currency_confirmation,password=password,operation_review=operation_review)
        if doc['result']['institution']=='plata' and doc['result']['format'] in ('pdf','image'):
            from .book_plata import prepare
            return prepare(self,doc,content)
        if doc['result']['institution']=='fondeadora' and doc['result']['format']=='pdf':
            from .book_fondeadora import prepare
            return prepare(self,doc,content,currency_confirmation=currency_confirmation,investment_review=fondeadora_investment_review)
        if doc['result']['institution']=='fondeadora' and doc['result']['format']=='image':
            from .book_fondeadora import prepare
            return prepare(self,doc,content,investment_review=fondeadora_investment_review or {'intent':'investment_statement'})
        if doc['result']['institution']=='didi' and doc['result']['format'] in ('pdf','image'):
            from .book_didi import prepare
            return prepare(self,doc,content)
        if doc['result']['institution']=='bancoppel' and doc['result']['format'] in ('pdf','image'):
            from .book_bancoppel import prepare
            return prepare(self,doc,content)
        if doc['result']['institution']=='mifel' and doc['result']['format'] in ('pdf','image'):
            return self._mifel_plan(doc,content)
        identifier=doc['id']
        plan=dict(document_id=identifier, revision=doc['revision'], status='blocked', can_confirm=False,
                  issues=[], warnings=[], periods=[], movements=[], transfers=[])
        is_image=doc['result'].get('institution')=='openbank' and doc['result'].get('format')=='image'
        if doc['result']['institution']!='openbank' or doc['result']['format'] not in ('pdf','image'):
            plan['issues'].append('La confirmación financiera de este formato todavía no está implementada.');return plan,()
        ocr_lines=[]
        if is_image:
            source=doc['result'].get('ocr') or {}
            plan['source_format']='image_ocr'
            ocr_lines=source.get('lines') or []
            if not ocr_lines or source.get('document_id')!=identifier or sha256(content).hexdigest()!=identifier:
                plan['issues'].append('La evidencia OCR Openbank no corresponde al original o está incompleta.')
                return plan,()
            plan['ocr_evidence']={'original_id':identifier,'image_format':source.get('image_format'),
                'original_size':source.get('original_size'),'working_size':source.get('working_size'),
                'orientation_applied':source.get('orientation_applied'),'languages':source.get('languages'),
                'page_count':source.get('page_count',1),
                'page_count':source.get('page_count',1),'issues':source.get('issues',[]),'lines':ocr_lines}
            for line in ocr_lines:
                try:confidence=Decimal(str(line['confidence']))
                except (KeyError,InvalidOperation,TypeError):
                    plan['issues'].append('Falta confianza verificable en una línea OCR Openbank.');continue
                if not confidence.is_finite() or confidence<Decimal('85'):
                    plan['issues'].append('Confianza OCR insuficiente en '+str(line.get('id','línea desconocida'))+'.')
            if source.get('issues'):plan['issues'].extend(source['issues'])
            if plan['issues']:
                plan['issues']=list(dict.fromkeys(plan['issues']))
                return plan,()
        previews={}
        selected_lanes=[]
        for lane,cls in (('debit',OpenbankDebitReader),('investments',OpenbankInvestmentReader)):
            view=doc['result']['views'].get(lane,{})
            if is_image and not cls().image_section_present(ocr_lines):
                plan['warnings'].append('Vista '+lane+': no aparece completa en esta imagen; excluida del lote financiero.')
                continue
            if is_image:selected_lanes.append(lane)
            if view.get('status')!='extracted':
                if is_image:
                    plan['issues'].append('La vista Openbank '+lane+' identificada en la imagen no pudo extraerse.')
                    continue
                plan['warnings'].append('Vista '+lane+': no disponible; excluida del lote financiero.')
                continue
            expected_mode='ocr' if is_image else 'specialized'
            if view.get('mode')!=expected_mode:
                plan['warnings'].append('Vista '+lane+': lectura documental excluida del lote financiero.');continue
            try: preview=cls().read_ocr_lines(ocr_lines,identifier) if is_image else cls().read_pdf(content)
            except ValueError as error:
                plan['issues'].append(str(error));continue
            if not preview.reconciled:
                plan['issues'].extend(preview.issues);continue
            if not preview.account_fingerprint:
                plan['issues'].append('Falta identidad de cuenta publicada: no se inventa una cuenta.');continue
            previews[lane]=preview
        if is_image and len(selected_lanes)>1:
            plan['issues'].append('La imagen contiene ambas vistas; cargar una vista completa por original.')
            plan['issues']=list(dict.fromkeys(plan['issues']))
            return plan,()
        if not previews:
            plan['issues'].append('No hay vistas conciliadas con identidad verificable.');return plan,()
        if len({(p.period_start,p.period_end) for p in previews.values()})!=1:
            plan['issues'].append('Las dos vistas publican períodos diferentes.');return plan,()
        linked={}
        if len(previews)==2:
            for source,target in transfer_candidates(previews['debit'],previews['investments']):
                transfer=_hash([identifier,'internal',source,target])
                linked['debit',source]=transfer;linked['investments',target]=transfer
                plan['transfers'].append(dict(id=transfer,source=source,destination=target))
        ocr_by_line={index:line for index,line in enumerate(ocr_lines,1)}
        ocr_by_page_line={}
        page_line_counts={}
        for line in ocr_lines:
            page_number=int(line.get('page_number') or 1)
            page_line_counts[page_number]=page_line_counts.get(page_number,0)+1
            ocr_by_page_line[page_number,page_line_counts[page_number]]=line
        def ocr_payload(line):
            if not line:return None
            return {key:line.get(key) for key in ('id','text','confidence','box','words','page_number')}
        if is_image:
            summary_labels={
                'saldo_inicial':('saldo inicial','initial'), 'depositos':('depositos','deposits'),
                'retiro_en_efectivo':('retiro en efectivo','cash_withdrawals'),
                'otros_cargos':('otros cargos','other_charges'), 'saldo_final':('saldo final','final'),
                'interes':('interes aplicable o rendimientos','interest'),
                'impuestos_retenidos':('impuestos retenidos','withholding'),
                'comisiones':('comisiones cobradas','fees'),
            }
            plan['summary_ocr_evidence']={}
            for lane,preview in previews.items():
                for key,(label,attribute) in summary_labels.items():
                    expected=getattr(preview.summary,attribute)
                    matches=[]
                    for number,line in ocr_by_line.items():
                        from .openbank import _fold
                        folded=' '.join(_fold(str(line.get('text',''))).split())
                        if not folded.startswith(label):continue
                        amount=re.search(r'\$\s*(-?(?:\d{1,3}(?:,\d{3})+|\d+)\.\d{2})(?![\d,.])',folded)
                        if amount:
                            try:value=Decimal(amount.group(1).replace(',',''))
                            except InvalidOperation:continue
                            if value==expected:matches.append((number,line))
                    if len(matches)!=1:
                        plan['issues'].append('Evidencia OCR ausente o ambigua para '+label+' Openbank.')
                    else:plan['summary_ocr_evidence'][key]=ocr_payload(matches[0][1])
                from .openbank import _fold
                rate_matches=[line for line in ocr_lines if re.match(r'^\s*tasa bruta de interes anual\s+\d+(?:\.\d+)?\s*%',_fold(str(line.get('text',''))),re.I)]
                if len(rate_matches)!=1:plan['issues'].append('Evidencia OCR ausente o ambigua para tasa informativa Openbank.')
                else:plan['summary_ocr_evidence']['tasa_anual_informativa']=ocr_payload(rate_matches[0])
        movements=[]
        internal={'to_investments','from_investments','from_debit','to_debit'}
        for lane,preview in previews.items():
            account='openbank:'+preview.account_fingerprint
            period=dict(document_id=identifier,lane=lane,account=account,unit='MXN',
                start=str(preview.period_start),end=str(preview.period_end),
                initial=str(preview.summary.initial),final=str(preview.summary.final))
            plan['periods'].append(period)
            previous=self.db.execute('SELECT start,end,initial,final FROM book_periods WHERE account=? ORDER BY start',(account,)).fetchall()
            for start,end,initial,final in previous:
                if start<=period['end'] and end>=period['start']:
                    plan['issues'].append('Período superpuesto en '+lane+': revisar documentos antes de duplicar operaciones.')
                if date.fromisoformat(end)+timedelta(days=1)==preview.period_start and Decimal(final)!=preview.summary.initial:
                    plan['issues'].append('Saldo inicial no coincide con cierre anterior en '+lane+'.')
                if preview.period_end+timedelta(days=1)==date.fromisoformat(start) and Decimal(initial)!=preview.summary.final:
                    plan['issues'].append('Saldo final no coincide con apertura siguiente en '+lane+'.')
            for row in preview.rows:
                source_line=ocr_by_page_line.get((row.page,row.line)) if is_image else None
                if is_image and source_line is None:
                    plan['issues'].append('Falta vínculo de evidencia OCR para movimiento Openbank, página '+str(row.page)+', línea '+str(row.line)+'.')
                    continue
                outgoing=row.withdrawal>0
                kind=Kind.WITHDRAWAL if outgoing else Kind.CONTRIBUTION
                origin=Origin.UNKNOWN
                transfer=None
                if row.category=='interest': kind=Kind.INTEREST;origin=None
                elif row.category in internal:
                    transfer=linked.get((lane,row.locator))
                    if not transfer:
                        plan['issues'].append('Transferencia propia sin pareja única: '+lane+', '+row.locator)
                        continue
                    origin=Origin.OWN_TRANSFER
                elif row.category!='debit_movement':
                    plan['issues'].append('Concepto sin normalización: '+row.locator);continue
                locator='imagen OCR, página '+str(row.page)+', línea '+str(row.line) if is_image else row.locator
                reference='document:'+identifier+':'+locator
                movement=Movement(movement_id('openbank',account,reference),account,'MXN',row.effective_date,
                    kind,row.withdrawal if outgoing else row.deposit,Evidence(identifier,locator),origin,transfer)
                movements.append(movement)
                movement_plan=plain(movement)|dict(lane=lane,description=row.description)
                if is_image:movement_plan['ocr_evidence']=ocr_payload(source_line)
                plan['movements'].append(movement_plan)
            # El cero está publicado: no significa retención desconocida ni es un cargo adicional.
            zero=Movement(movement_id('openbank',account,'document:'+identifier+':isr-summary'),account,'MXN',
                preview.period_end,Kind.WITHHOLDING,preview.summary.withholding,Evidence(identifier,'resumen '+lane+': impuestos retenidos'))
            movements.append(zero);plan['movements'].append(plain(zero)|dict(lane=lane,description='ISR publicado en resumen'))
            if is_image:
                zero_plan=plan['movements'][-1]
                zero_plan['ocr_evidence']=plan.get('summary_ocr_evidence',{}).get('impuestos_retenidos')
            net=_sum(m.signed_amount for m in movements if m.account==account)
            if _sum((preview.summary.initial,net))!=preview.summary.final:
                plan['issues'].append('Normalización no reconstruye el saldo final en '+lane+'.')
        if any(m.origin==Origin.UNKNOWN for m in movements):
            plan['warnings'].append('Entradas/salidas de débito sin origen acreditado quedan pendientes; no cuentan como capital externo confirmado.')
        plan['warnings'].append('Saldos iniciales guardados como anclas de cada período, sin convertirlos en aportaciones ni sumarlos entre meses.')
        plan['warnings'].append('Las referencias por documento/página/línea no prueban identidad entre PDFs; períodos superpuestos requieren revisión.')
        plan['issues']=list(dict.fromkeys(plan['issues']))
        if not plan['issues']:
            plan.update(status='ready',can_confirm=True)
        plan['state_hash']=self._state_hash()
        plan['plan_hash']=_hash(plan)
        return plan,tuple(movements)

    def _mifel_plan(self, doc, content):
        from .mifel import MifelReader, amount_values, fold, split_image_ocr_pages
        identifier=doc['id']
        plan=dict(document_id=identifier,institution='mifel',revision=doc['revision'],status='blocked',can_confirm=False,
                  issues=[],warnings=[],periods=[],movements=[],transfers=[],payment_groups=[])
        is_image=doc['result'].get('format')=='image'
        ocr_lines=[];second_page_start=0
        if is_image:
            source=doc['result'].get('ocr') or {}
            ocr_lines=source.get('lines') or []
            plan['source_format']='image_ocr'
            if not ocr_lines:
                plan['issues'].append('La imagen no conserva líneas OCR revisables; no se interpreta como estado vacío.')
                return plan,()
            if source.get('document_id')!=identifier or sha256(content).hexdigest()!=identifier:
                plan['issues'].append('La evidencia OCR Mifel no corresponde al original cargado.')
                return plan,()
            plan['ocr_evidence']={'original_id':identifier,'image_format':source.get('image_format'),
                'original_size':source.get('original_size'),'working_size':source.get('working_size'),
                'orientation_applied':source.get('orientation_applied'),'languages':source.get('languages'),
                'issues':source.get('issues',[]),'lines':ocr_lines}
            if source.get('issues'):
                plan['issues'].extend(source['issues'])
            for line in ocr_lines:
                try:confidence=Decimal(str(line['confidence']))
                except (KeyError,InvalidOperation,TypeError):
                    plan['issues'].append('Falta confianza verificable en una línea OCR.');continue
                if not confidence.is_finite() or confidence<Decimal('85'):
                    plan['issues'].append('Confianza OCR insuficiente en '+str(line.get('id','línea desconocida'))+'.')
            if plan['issues']:
                plan['issues']=list(dict.fromkeys(plan['issues']))
                return plan,()
        # Las dos pestañas describen una misma cuenta remunerada, no dos cuentas.
        for lane in ('debit','investments'):
            view=doc['result']['views'].get(lane,{})
            required_mode='ocr' if is_image else 'specialized'
            if view.get('status')!='extracted' or view.get('mode')!=required_mode:
                plan['issues'].append('Mifel requiere ambas vistas completas de la cuenta compartida.');return plan,()
            if is_image and not view.get('reconciled'):
                details=[issue for issue in view.get('issues',[]) if 'OCR no autoriza importación' not in issue]
                plan['issues'].extend(details or ['Una vista OCR Mifel no concilia con el estado completo.'])
        if plan['issues']:
            plan['issues']=list(dict.fromkeys(plan['issues']))
            return plan,()
        try:
            if is_image:
                image_pages,second_page_start=split_image_ocr_pages([line.get('text','') for line in ocr_lines])
                preview=MifelReader('investments').read_pages(image_pages,identifier,ocr=True)
            else:preview=MifelReader('investments').read_pdf(content)
        except ValueError as error:
            plan['issues'].append(str(error));return plan,()
        if not preview.reconciled:
            plan['issues'].extend(dict.fromkeys(preview.issues+preview.detail_issues));return plan,()
        if not preview.account_fingerprint:
            plan['issues'].append('Falta identidad de la cuenta remunerada Mifel.');return plan,()
        account='mifel:'+preview.account_fingerprint
        period=dict(document_id=identifier,lane='investments',account=account,unit=preview.summary.unit,
            start=str(preview.period_start),end=str(preview.period_end),
            initial=str(preview.summary.initial),final=str(preview.summary.final),
            shared_account=True,view_lanes=['debit','investments'])
        plan['periods'].append(period)
        self._check_period(plan,period)
        movements=[];zero_interest=[]
        ocr_by_line={index:line for index,line in enumerate(ocr_lines,1)}
        def source_line_number(page,line):
            if page==1:return line
            if page==2:return second_page_start+line
            return None
        def ocr_line_for(page,line):
            number=source_line_number(page,line)
            return (number,ocr_by_line.get(number)) if number is not None else (None,None)
        def ocr_payload(line):
            return {key:line.get(key) for key in ('id','text','confidence','box')} if line else None
        if is_image:
            def published_line(label,values):
                matches=[(number,line) for number,line in ocr_by_line.items()
                    if fold(label) in fold(line.get('text',''))
                    and amount_values(line.get('text',''))==tuple(values)]
                return matches[0][1] if len(matches)==1 else None
            checks=(
                ('saldo_inicial','saldo inicial',(preview.summary.initial,)),
                ('saldo_corte','saldo a fecha de corte',(preview.summary.final,)),
                ('retiros_y_depositos','suma de retiros y depósitos',(preview.summary.withdrawals,preview.summary.credits)),
                ('interes_e_isr_publicados','cuenta a la vista',(preview.summary.gross_interest,preview.summary.withholding)))
            plan['summary_ocr_evidence']={}
            for key,label,values in checks:
                line=published_line(label,values)
                if line is None:
                    plan['issues'].append('Evidencia OCR ausente o ambigua para '+label+' Mifel.')
                else:plan['summary_ocr_evidence'][key]=ocr_payload(line)
        for row in preview.entries:
            source_number,source_line=ocr_line_for(row.page,row.line) if is_image else (None,None)
            locator=f'imagen OCR, linea {source_number}' if is_image else f'pagina {row.page}, linea {row.line}'
            if is_image and source_line is None:
                plan['issues'].append('Falta vínculo entre movimiento Mifel y línea OCR '+locator+'.');continue
            origin=None
            if row.category=='interest_paid': kind=Kind.INTEREST;value=row.credit
            elif row.category=='withholding': kind=Kind.WITHHOLDING;value=row.debit
            elif row.category=='transfer_unmatched':
                kind=Kind.CONTRIBUTION if row.credit is not None else Kind.WITHDRAWAL
                value=row.credit if row.credit is not None else row.debit
                origin=Origin.UNKNOWN
            else:
                plan['issues'].append('Concepto Mifel sin normalización: '+locator);continue
            if value is None:
                plan['issues'].append('Importe Mifel sin columna acreditada: '+locator);continue
            if value==0 and kind==Kind.INTEREST:
                observation=dict(reference=row.reference,effective_date=str(row.effective_date),locator=locator)
                if is_image:observation['ocr_evidence']=ocr_payload(source_line)
                zero_interest.append(observation)
                continue
            if value==0 and kind!=Kind.WITHHOLDING:
                plan['issues'].append('Transferencia Mifel de importe cero requiere revisión: '+locator);continue
            # No se supone que un folio sea globalmente único en todos los ejercicios.
            reference='period:'+period['start']+':'+period['end']+':'+row.reference
            movement=Movement(movement_id('mifel',account,reference),account,preview.summary.unit,row.effective_date,
                kind,value,Evidence(identifier,locator),origin)
            movements.append(movement)
            movement_plan=plain(movement)|dict(lane='investments',shared_account=True,
                reference=row.reference,description=row.description_printed,
                accrual_start=plain(row.accrual_start),accrual_end=plain(row.accrual_end))
            if is_image:movement_plan['ocr_evidence']=ocr_payload(source_line)
            plan['movements'].append(movement_plan)
        if not any(m.kind==Kind.WITHHOLDING for m in movements) and preview.summary.withholding==0:
            zero=Movement(movement_id('mifel',account,'period:'+period['start']+':'+period['end']+':isr-summary'),
                account,preview.summary.unit,preview.period_end,Kind.WITHHOLDING,Decimal('0'),
                Evidence(identifier,'resumen cuenta remunerada: ISR retenido'))
            movements.append(zero)
            zero_plan=plain(zero)|dict(lane='investments',shared_account=True,description='ISR cero publicado en resumen')
            if is_image:
                evidence=plan.get('summary_ocr_evidence',{}).get('interes_e_isr_publicados')
                if evidence:zero_plan['ocr_evidence']=evidence
            plan['movements'].append(zero_plan)
        plan['payment_groups']=[]
        for group in preview.income_groups:
            group_plan=plain(group)
            if is_image:
                linked=[]
                for page,line in group.source_lines:
                    number,source_line=ocr_line_for(page,line)
                    if source_line is None:plan['issues'].append('Falta evidencia OCR para grupo de rendimiento Mifel.')
                    else:linked.append(ocr_payload(source_line))
                group_plan['ocr_evidence']=linked
            plan['payment_groups'].append(group_plan)
        plan['zero_interest_observations']=zero_interest
        plan['reported_terms']={key:plain(getattr(preview.summary,key)) for key in
            ('annual_rate_reported','gat_nominal','gat_real','average_balance')}
        if _sum((preview.summary.initial,*(m.signed_amount for m in movements)))!=preview.summary.final:
            plan['issues'].append('La normalización Mifel no reconstruye su cierre; no se ajusta el saldo.')
        if _sum(m.amount for m in movements if m.kind==Kind.INTEREST)!=preview.summary.gross_interest:
            plan['issues'].append('Interés Mifel normalizado no coincide con el resumen.')
        if _sum(m.amount for m in movements if m.kind==Kind.WITHHOLDING)!=preview.summary.withholding:
            plan['issues'].append('ISR Mifel normalizado no coincide con el resumen.')
        plan['warnings'].extend([
            'Débito e inversiones muestran la misma cuenta remunerada Mifel: se importa una sola vez, sin traspaso ficticio entre pestañas.',
            'El cobro conserva su fecha publicada; el rango remunerado se guarda aparte aunque alcance otro mes o un fin de semana.',
            'Interés bruto e ISR se registran por sus filas; el grupo de rendimiento neto y el resumen no generan cobros o retenciones adicionales.',
            'Las tasas/GAT son los valores históricos del estado, sin recalcular devengo ni impuesto anual.',
            'Los saldos iniciales son anclas documentales. Los períodos superpuestos se bloquean y los huecos permanecen visibles.'])
        if any(m.origin==Origin.UNKNOWN for m in movements):
            plan['warnings'].append('Aportaciones/retiros SPEI quedan con origen pendiente; no se acredita capital externo ni contrapartida propia por coincidencia de importe.')
        plan['issues']=list(dict.fromkeys(plan['issues']))
        if not plan['issues']:plan.update(status='ready',can_confirm=True)
        plan['state_hash']=self._state_hash();plan['plan_hash']=_hash(plan)
        return plan,tuple(movements)

    def _check_period(self, plan, period, label='cuenta remunerada'):
        previous=self.db.execute('SELECT start,end,initial,final FROM book_periods WHERE account=? ORDER BY start',
                                 (period['account'],)).fetchall()
        for start,end,initial,final in previous:
            if start<=period['end'] and end>=period['start']:
                plan['issues'].append('Período superpuesto en '+label+': revisar documentos antes de duplicar operaciones.')
            if date.fromisoformat(end)+timedelta(days=1)==date.fromisoformat(period['start']) and Decimal(final)!=Decimal(period['initial']):
                plan['issues'].append('Saldo inicial no coincide con cierre anterior en '+label+'.')
            if date.fromisoformat(period['end'])+timedelta(days=1)==date.fromisoformat(start) and Decimal(initial)!=Decimal(period['final']):
                plan['issues'].append('Saldo final no coincide con apertura siguiente en '+label+'.')

    def confirm(self, identifier, *, revision, plan_hash, currency_confirmation=None, password=None, cash_opening_confirmation=None, operation_review=None, fondeadora_investment_review=None):
        # Bloquea cambios de la bandeja mientras se comprueba y confirma el plan.
        # Solo la base financiera se modifica: un único commit abarca todo el lote.
        with Inbox(self.inbox_path) as inbox:
            inbox.db.execute('BEGIN IMMEDIATE')
            try:
                doc=inbox.get(identifier)
                with self.store._transaction():
                    existing=self._existing(identifier)
                    if type(revision) is not int or revision!=doc['revision']:
                        raise ValueError('Revisión desactualizada: vuelve a preparar la importación.')
                    content=inbox.original(identifier)
                    component_key=self._requested_component_key(doc,content,fondeadora_investment_review)
                    vault_review=component_key is not None and component_key.startswith('fondeadora:vault:')
                    product_key=self._vault_product_key(doc,content,fondeadora_investment_review) if vault_review else None
                    if existing and self._component_imported(existing,component_key):
                        return existing | dict(duplicate=True)
                    plan,movements=self._plan(doc,content,currency_confirmation=currency_confirmation,password=password,cash_opening_confirmation=cash_opening_confirmation,operation_review=operation_review,fondeadora_investment_review=fondeadora_investment_review)
                    if not plan['can_confirm']: raise ValueError('El plan contiene problemas pendientes; no se importó nada.')
                    if plan_hash!=plan['plan_hash']:
                        raise ValueError('El plan o el libro cambió: vuelve a preparar la importación.')
                    starts=[date.fromisoformat(p['start']) for p in plan['periods']]
                    ends=[date.fromisoformat(p['end']) for p in plan['periods']]
                    self.store.register_document(content,doc['result']['institution'],min(starts),max(ends))
                    self.store.review_document(identifier,'approved','Confirmación explícita del plan financiero '+plan_hash)
                    self.store.record_many(movements)
                    for p in plan['periods']:
                        self.db.execute('INSERT INTO book_periods VALUES(?,?,?,?,?,?,?,?)',tuple(p[k] for k in
                            ('document_id','lane','account','unit','start','end','initial','final')))
                    component_plan=json.loads(json.dumps(plan,ensure_ascii=False))
                    component_record=dict(key=component_key,plan_hash=plan_hash,plan=component_plan,
                        periods=plan.get('periods',[]),evidence_review=plan.get('evidence_review'))
                    if existing:
                        stored=self.db.execute('SELECT plan_json FROM book_batches WHERE document_id=?',(identifier,)).fetchone()
                        combined=json.loads(stored[0])
                        for key in ('periods','movements','transfers','investment_transfer_evidence'):
                            if plan.get(key):combined.setdefault(key,[]).extend(plan[key])
                        combined.setdefault('components',[]).append(component_record)
                        if vault_review:
                            product=dict(product_key=product_key,plan_hash=plan_hash,
                                product_name=plan['periods'][0].get('product_name'),
                                evidence_review=plan.get('evidence_review'),periods=plan['periods'],plan=component_plan)
                            combined.setdefault('vault_products',[]).append(product)
                        combined['plan_hash']=_hash(combined)
                        self.db.execute('UPDATE book_batches SET source_revision=?,plan_hash=?,plan_json=? WHERE document_id=?',
                            (revision,combined['plan_hash'],json.dumps(combined,ensure_ascii=False),identifier))
                    elif vault_review:
                        product=dict(product_key=product_key,plan_hash=plan_hash,
                            product_name=plan['periods'][0].get('product_name'),
                            evidence_review=plan.get('evidence_review'),periods=plan['periods'],plan=component_plan)
                        plan['vault_products']=[product]
                        plan['components']=[component_record]
                        self.db.execute('INSERT INTO book_batches(document_id,source_revision,plan_hash,plan_json) VALUES(?,?,?,?)',
                            (identifier,revision,plan_hash,json.dumps(plan,ensure_ascii=False)))
                    else:
                        if doc['result']['institution']=='fondeadora':
                            plan['components']=[component_record]
                        self.db.execute('INSERT INTO book_batches(document_id,source_revision,plan_hash,plan_json) VALUES(?,?,?,?)',
                                        (identifier,revision,plan_hash,json.dumps(plan,ensure_ascii=False)))
                return plan | dict(status='imported',can_confirm=False,duplicate=False)
            finally:
                inbox.db.rollback()  # No modifica originales ni resultados de extracción.

    def transfer_overview(self):
        from .book_transfers import overview
        return overview(self)

    def transfer_plan(self,outgoing_id,incoming_id,*,ownership_confirmed=False):
        from .book_transfers import plan
        return plan(self,outgoing_id,incoming_id,ownership_confirmed)

    def confirm_transfer(self,outgoing_id,incoming_id,*,ownership_confirmed,plan_hash):
        from .book_transfers import confirm
        return confirm(self,outgoing_id,incoming_id,ownership_confirmed,plan_hash)

    def evolution(self):
        from .evolution import report
        return report(self)

    def summary(self):
        ledger=self.store.load_ledger()
        accounts=[]
        for account,unit,lane in self.db.execute('SELECT DISTINCT account,unit,lane FROM book_periods ORDER BY account'):
            periods=self.db.execute('SELECT start,end,initial,final FROM book_periods WHERE account=? ORDER BY start',(account,)).fetchall()
            gaps=[]
            for previous,next_ in zip(periods,periods[1:]):
                if date.fromisoformat(previous[1])+timedelta(days=1)<date.fromisoformat(next_[0]):
                    gaps.append(dict(start=str(date.fromisoformat(previous[1])+timedelta(days=1)),end=str(date.fromisoformat(next_[0])-timedelta(days=1))))
            selected=[m for m in ledger.movements if m.account==account]
            retained=[m.signed_amount.copy_negate() for m in selected if m.kind in (Kind.WITHHOLDING,Kind.WITHHOLDING_REFUND)]
            batches=[json.loads(row[0]) for row in self.db.execute(
                'SELECT b.plan_json FROM book_batches b JOIN book_periods p USING(document_id) WHERE p.account=?',(account,))]
            withholding_complete=not any(b.get('withholding_status')=='unknown' for b in batches)
            interest_complete=not any(b.get('interest_status')=='unknown' for b in batches)
            source_profile=account.split(':',1)[0]
            institution='fintual' if source_profile=='alpaca' else source_profile
            display_lane='investments' if lane.startswith('investments:vault:') else lane
            charge_kinds=(Kind.FEE,Kind.FEE_REFUND,Kind.VAT_PAID,Kind.VAT_REFUND) if institution=='plata' else (Kind.FEE,Kind.FEE_REFUND)
            accounts.append(dict(account=account,institution=institution,lane=display_lane,unit=unit,shared_account=institution in ('mifel','didi'),
                custodian='alpaca' if source_profile=='alpaca' else None,
                portfolio=next((p.get('product_name') for b in batches for p in b.get('periods',[]) if p.get('account')==account and p.get('product_name')),None) if institution in ('nu','fondeadora','plata') else 'Acciones USD' if source_profile=='alpaca' else 'Fondos MXN' if institution=='fintual' else None,
                role=('cajitas_aggregate' if lane=='investments' else 'cajita' if lane.startswith('investments:') else 'collateral' if lane=='guarantee' else None) if institution=='nu' else 'transit' if institution=='bancoppel' else 'fund_cash' if institution in ('fintual','alpaca','cetesdirecto') else None,
                first_period=periods[0][0],through=periods[-1][1],closing=periods[-1][3],
                periods=len(periods),gaps=gaps,
                interest=str(_sum(m.signed_amount for m in selected if m.kind in (Kind.INTEREST,Kind.INTEREST_REVERSAL))) if interest_complete else None,
                interest_complete=interest_complete,
                interest_reported=str(_sum(Decimal(b['interest_reported_observation']) for b in batches if 'interest_reported_observation' in b)) if institution=='cetesdirecto' else None,
                security_proceeds=str(_sum(m.amount for m in selected if m.kind==Kind.SECURITY_PROCEEDS)),
                withholding=str(_sum(retained)) if retained and withholding_complete else None,
                withholding_documented=str(_sum(retained)) if retained else None,withholding_complete=withholding_complete,
                interest_net_of_withholding=str(_sum(m.signed_amount for m in selected if m.kind in (Kind.INTEREST,Kind.INTEREST_REVERSAL,Kind.WITHHOLDING,Kind.WITHHOLDING_REFUND))) if retained and withholding_complete and interest_complete else None,
                vat_received=str(_sum(m.signed_amount for m in selected if m.kind in (Kind.VAT_RECEIVED,Kind.VAT_RECEIVED_REVERSAL))),
                vat_paid=str(_sum(m.signed_amount.copy_negate() for m in selected if m.kind in (Kind.VAT_PAID,Kind.VAT_REFUND))),
                rewards=str(_sum(m.amount for m in selected if m.kind==Kind.REWARD)),
                dividends=str(_sum(m.amount for m in selected if m.kind==Kind.DIVIDEND)),
                foreign_withholding=str(_sum(m.amount for m in selected if m.kind==Kind.FOREIGN_WITHHOLDING)),
                income_net_foreign_withholding=str(_sum(m.signed_amount for m in selected if m.kind in (Kind.INTEREST,Kind.INTEREST_REVERSAL,Kind.DIVIDEND,Kind.FOREIGN_WITHHOLDING))),
                charges_fees_and_vat=str(_sum(m.signed_amount.copy_negate() for m in selected if m.kind in charge_kinds)),
                pending_origins=sum(m.origin==Origin.UNKNOWN for m in selected)))
        return dict(accounts=accounts,documents=self.db.execute('SELECT COUNT(*) FROM book_batches').fetchone()[0],
            movements=len(ledger.movements),note='Cierres documentales por cuenta y fecha; intereses y retenciones de períodos importados. No acredita historia completa ni saldo actual de mercado.')
