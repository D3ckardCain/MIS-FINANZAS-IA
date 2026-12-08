"""Plata credit-card statement classification and isolated liability ledger."""
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import BytesIO
import json
import re
from pathlib import Path
from pypdf import PdfReader

from .intake import Inbox
from .ledger import Kind
from .readers import fold, periods, ReaderError
from .storage import Store


KINDS = {"purchase", "cash_advance", "interest", "fee", "tax", "payment", "refund", "reward", "other_credit", "other_charge", "unmapped"}
INCREASE = {"purchase", "cash_advance", "interest", "fee", "tax", "other_charge"}
DECREASE = {"payment", "refund", "reward", "other_credit"}
MONEY = re.compile(r"[−-]?\s*\$?\s*(?:(?:\d{1,3}(?:,\d{3})+)|\d+)\.\d{2}")
CURRENCY_AMOUNT = re.compile(r"[−-]?\s*\$\s*(?:(?:\d{1,3}(?:,\d{3})+)|\d+)\.\d{2}")
CARD_ACCOUNT_KEY = re.compile(r"[a-z][a-z0-9._-]{0,63}")
CARD_ACCOUNT_PREFIX = "plata:credit:"
DATE_TOKEN = r"(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}[- /]+(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic)[a-z]*[- /]+\d{2,4})"


def amount(raw):
    return Decimal(re.sub(r"[\s$,]", "", raw).replace("−", "-"))


def is_credit_statement(text):
    """Recognize the credit statement without routing it to debit/investment readers."""
    value = fold(text)
    return ("banco plata" in value and "credito" in value and
            bool(re.search(r"fecha.{0,20}corte", value)) and
            bool(re.search(r"fecha.{0,30}limite.{0,20}pago", value)))


def _dates(text):
    matches = []
    for start, end in periods(text):
        matches.append((start, end))
    if len(matches) != 1:
        raise ReaderError("Período de facturación de Plata Crédito ausente o ambiguo.")
    return matches[0]


def _category(description, value):
    text = fold(description)
    rules = (
        ("payment", r"pago(?:\s+recibido|\s+aplicado|\s+de\s+tarjeta|\s+spei|\s+por\s+transferencia)?\b"),
        ("refund", r"devolucion|reembolso|cancelacion|aclaracion procedente"),
        ("reward", r"cashback|bonificacion|recompensa"),
        ("interest", r"interes(?:es)?(?: ordinario| moratorio)?"),
        ("tax", r"\biva\b|impuesto"),
        ("fee", r"comision|cuota"),
        ("cash_advance", r"disposicion de efectivo|retiro de efectivo"),
        ("purchase", r"\bcompra\b|\bcargo\b|consumo"),
    )
    found = [kind for kind, pattern in rules if re.search(pattern, text)]
    if len(found) != 1:
        return "unmapped"
    return found[0]


class PlataCreditReader:
    """Conservative PDF extractor; retains both source dates and exact evidence."""
    def read_pdf(self, content):
        try:
            from io import BytesIO
            from pypdf import PdfReader
            pdf = PdfReader(BytesIO(content))
            if pdf.is_encrypted:
                raise ReaderError("PDF Plata Crédito cifrado.")
            pages = tuple(page.extract_text(extraction_mode="layout") or "" for page in pdf.pages)
        except ReaderError:
            raise
        except Exception as error:
            raise ReaderError("PDF Plata Crédito no legible.") from error
        return self.read_pages(pages, sha256(content).hexdigest())

    def read_pages(self, pages, identifier):
        text = "\n".join(pages)
        if not is_credit_statement(text):
            raise ReaderError("El documento no acredita un estado de tarjeta Plata Crédito.")
        if not 1 <= len(pages) <= 20 or any(not page.strip() for page in pages):
            raise ReaderError("Páginas del estado Plata Crédito incompletas o fuera de rango.")
        start, end = _dates(text)
        if end < start:
            raise ReaderError("Período Plata Crédito invertido.")
        # The extracted statement rows are observations. Financial confirmation
        # requires a reviewed row-by-row plan from the original, never OCR alone.
        lines = []
        for page_no, page in enumerate(pages, 1):
            for line_no, raw in enumerate(page.splitlines(), 1):
                if not raw.strip():
                    continue
                dates = list(re.finditer(r"(?<!\w)("+DATE_TOKEN+r")(?!\w)", raw, re.I))
                values = list(CURRENCY_AMOUNT.finditer(raw))
                if len(dates) >= 2 and len(values) == 1:
                    description = raw[dates[1].end():values[0].start()].strip()
                    try:
                        from .readers import parse_date
                        operation_date = parse_date(dates[0].group(1))
                        posting_date = parse_date(dates[1].group(1))
                    except ValueError:
                        continue
                    value = amount(values[0].group(0))
                    lines.append(dict(operation_date=str(operation_date), posting_date=str(posting_date),
                        description=description, amount=str(value.copy_abs()),
                        printed_sign="negative" if value < 0 else "positive", kind=_category(description, value),
                        page=page_no, line=line_no, quote=raw.strip()))
        return dict(document_id=identifier, period_start=str(start), period_end=str(end),
            rows=lines, pages=len(pages), status="review_required",
            issues=["Revisa el original y clasifica/cita todas las filas antes de confirmar."])


def _hash(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


class PlataCreditBook:
    """Local credit-card liability book isolated from assets and investment capital."""
    def __init__(self, inbox_path):
        self.inbox_path = Path(inbox_path)
        self.store = Store(self.inbox_path.with_name(self.inbox_path.name + ".ledger.sqlite3"))
        self.db = self.store._db
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS plata_credit_batches(
                document_id TEXT PRIMARY KEY, source_revision INTEGER NOT NULL,
                plan_hash TEXT NOT NULL, plan_json TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS plata_credit_periods(
                document_id TEXT PRIMARY KEY, account TEXT NOT NULL, start TEXT NOT NULL, end TEXT NOT NULL,
                opening TEXT NOT NULL, closing TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS plata_credit_rows(
                row_id TEXT PRIMARY KEY, document_id TEXT NOT NULL, operation_date TEXT NOT NULL,
                posting_date TEXT NOT NULL, kind TEXT NOT NULL, amount TEXT NOT NULL,
                description TEXT NOT NULL, locator TEXT NOT NULL, quote TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS plata_credit_payment_links(
                payment_id TEXT PRIMARY KEY, cash_movement_id TEXT NOT NULL UNIQUE,
                plan_hash TEXT NOT NULL, plan_json TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS plata_credit_payment_groups(
                group_id TEXT PRIMARY KEY, payment_id TEXT NOT NULL UNIQUE,
                plan_hash TEXT NOT NULL, plan_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS plata_credit_payment_group_legs(
                group_id TEXT NOT NULL REFERENCES plata_credit_payment_groups(group_id),
                cash_movement_id TEXT NOT NULL UNIQUE,
                PRIMARY KEY(group_id,cash_movement_id)
            );
            CREATE TABLE IF NOT EXISTS plata_credit_payment_group_payments(
                group_id TEXT NOT NULL REFERENCES plata_credit_payment_groups(group_id),
                payment_id TEXT NOT NULL UNIQUE,
                PRIMARY KEY(group_id,payment_id)
            );
            CREATE TABLE IF NOT EXISTS plata_credit_schema_migrations(
                migration TEXT PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)
        # Backfill groups created before multiple card-payment support.
        self.db.execute("INSERT OR IGNORE INTO plata_credit_payment_group_payments(group_id,payment_id) SELECT group_id,payment_id FROM plata_credit_payment_groups")
        # Migrate the old single-card key once; a newly selected `primary` alias must remain stable.
        self.db.execute("BEGIN IMMEDIATE")
        try:
            migration="plata_credit_alias_principal_v1"
            applied=self.db.execute("SELECT 1 FROM plata_credit_schema_migrations WHERE migration=?",(migration,)).fetchone()
            if not applied:
                self.db.execute("UPDATE plata_credit_periods SET account=? WHERE account='plata:credit:primary'", (CARD_ACCOUNT_PREFIX + "principal",))
                self.db.execute("INSERT INTO plata_credit_schema_migrations(migration) VALUES(?)",(migration,))
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:self.db.execute("ROLLBACK")
            raise

    def close(self): self.store.close()
    def __enter__(self): return self
    def __exit__(self, *args): self.close()

    @staticmethod
    def _source_pages(doc, content):
        if doc["result"].get("format") == "image":
            evidence = doc["result"].get("ocr") or {}
            if evidence.get("document_id") != doc["id"] or sha256(content).hexdigest() != doc["id"]:
                raise ValueError("La evidencia OCR no corresponde al original de Plata Crédito.")
            count = int(evidence.get("page_count", 0))
            if not 1 <= count <= 20:
                raise ValueError("Cantidad de páginas OCR ausente o fuera de rango.")
            if evidence.get("issues"):
                raise ValueError("La lectura OCR tiene páginas o líneas pendientes; revisa el original.")
            pages=[[] for _ in range(count)]
            for row in evidence.get("lines") or []:
                number=int(row.get("page_number",1))
                if not 1 <= number <= count:raise ValueError("Página OCR fuera de rango.")
                try:confidence=Decimal(str(row["confidence"]))
                except (KeyError,InvalidOperation,TypeError):raise ValueError("Falta confianza verificable en una línea OCR.")
                if not confidence.is_finite() or confidence < Decimal("85"):
                    raise ValueError("Confianza OCR insuficiente en Plata Crédito.")
                pages[number-1].append(row.get("text", ""))
            if any(not page for page in pages):raise ValueError("Una página de la imagen no tiene evidencia OCR.")
            return tuple("\n".join(page) for page in pages)
        return tuple((page.extract_text(extraction_mode="layout") or "") for page in PdfReader(BytesIO(content)).pages)

    def preview(self, identifier, *, revision, review=None):
        with Inbox(self.inbox_path) as inbox:
            doc = inbox.get(identifier)
            if type(revision) is not int or revision != doc["revision"]:
                raise ValueError("Revisión desactualizada; vuelve a abrir el documento.")
            if doc["result"].get("institution") != "plata":
                raise ValueError("El documento no pertenece a Plata.")
            original = inbox.original(identifier)
            pages=self._source_pages(doc,original)
            preview = PlataCreditReader().read_pages(pages,identifier)
            existing = self.db.execute("SELECT plan_json FROM plata_credit_batches WHERE document_id=?", (identifier,)).fetchone()
            if existing:
                stored=json.loads(existing[0])
                period=self.db.execute("SELECT account FROM plata_credit_periods WHERE document_id=?",(identifier,)).fetchone()
                account=period[0] if period else CARD_ACCOUNT_PREFIX+"principal"
                return stored | {"card_account":account[len(CARD_ACCOUNT_PREFIX):] if account.startswith(CARD_ACCOUNT_PREFIX) else account,
                    "status": "imported", "can_confirm": False, "duplicate": True}
            return self._plan(doc, preview, review, original)

    def _plan(self, doc, source, review, content):
        identifier = doc["id"]
        plan = dict(document_id=identifier, revision=doc["revision"], institution="plata", product="Plata Crédito",
            status="blocked", can_confirm=False, period_start=source["period_start"], period_end=source["period_end"],
            source_rows=source["rows"], movements=[], issues=[], warnings=[], review=review)
        state_hash = _hash(self.db.execute("SELECT account,start,end,opening,closing FROM plata_credit_periods ORDER BY account,start").fetchall())
        plan["state_hash"] = state_hash
        if not isinstance(review, dict) or review.get("intent") != "plata_credit_statement":
            plan["issues"].append("Completa la revisión del estado, sus cargos, pagos y evidencia.")
            plan["plan_hash"] = _hash(plan)
            return plan
        try:
            if review.get("complete_review") is not True:
                raise ValueError("Declara que revisaste todas las páginas y filas.")
            if review.get("ownership_confirmed") is not True:
                raise ValueError("Confirma que esta tarjeta pertenece a una cuenta propia.")
            card_account = str(review.get("card_account", "")).strip().lower()
            if not CARD_ACCOUNT_KEY.fullmatch(card_account) or re.search(r"(?<!\d)\d{12,19}(?!\d)", card_account):
                raise ValueError("Asigna un alias estable a esta tarjeta (por ejemplo, principal o plata-secundaria); no uses el número completo de tarjeta.")
            plan["card_account"] = card_account
            plan["review"] = dict(review, card_account=card_account)
            if review.get("unit") != "MXN":
                raise ValueError("La unidad MXN debe revisarse explícitamente; no se convierte moneda.")
            currency_evidence = review.get("currency_evidence") or {}
            currency_page=int(currency_evidence.get("page",0));currency_line=int(currency_evidence.get("line",0));currency_quote=str(currency_evidence.get("quote"," ")).strip()
            if currency_page<1 or currency_page>source["pages"] or not re.search(r"\bMXN\b",currency_quote,re.I):
                raise ValueError("Falta evidencia publicada que identifique la columna/saldo MXN.")
            currency_lines=self._source_pages(doc,content)[currency_page-1].splitlines()
            if currency_line>len(currency_lines) or currency_lines[currency_line-1].strip()!=currency_quote:
                raise ValueError("La cita de moneda no coincide con el original.")
            opening = Decimal(review["opening_balance"])
            closing = Decimal(review["closing_balance"])
            from io import BytesIO
            from pypdf import PdfReader
            source_pages = self._source_pages(doc,content)
            for key, expected in (("opening_evidence", opening), ("closing_evidence", closing)):
                evidence = review.get(key) or {}
                page = int(evidence.get("page", 0)); line = int(evidence.get("line", 0)); quote = str(evidence.get("quote", "")).strip()
                if not quote or page < 1 or page > source["pages"]:
                    raise ValueError("Falta evidencia localizada del saldo inicial/final publicado.")
                source_lines = source_pages[page-1].splitlines()
                if line > len(source_lines) or source_lines[line-1].strip() != quote:
                    raise ValueError("La cita del saldo no coincide con la línea indicada del original.")
                parsed = [amount(match.group(0)).copy_abs() for match in MONEY.finditer(quote)]
                if expected not in parsed:
                    raise ValueError("La cita del saldo no contiene el importe declarado.")
            rows = review["rows"]
            if not opening.is_finite() or not closing.is_finite() or opening < 0 or closing < 0:
                raise ValueError("Los saldos de la tarjeta deben ser importes no negativos y conocidos.")
            if not isinstance(rows, list) or not rows:
                raise ValueError("El estado requiere filas revisadas; no se interpreta vacío.")
            # Cite the original extraction exactly; never accept a paraphrased quote.
            prepared = []
            net = opening
            for index, row in enumerate(rows):
                kind = row.get("kind")
                if kind not in KINDS:
                    raise ValueError("Tipo de movimiento de crédito no admitido.")
                if kind == "unmapped":
                    raise ValueError("Hay un movimiento sin tratamiento de pasivo; clasifícalo antes de importar.")
                value = Decimal(row["amount"])
                if not value.is_finite() or value <= 0:
                    raise ValueError("Cada movimiento requiere importe positivo exacto.")
                op = date.fromisoformat(row["operation_date"]); post = date.fromisoformat(row["posting_date"])
                page = int(row["page"]); line = int(row["line"])
                quote = str(row["quote"]).strip(); description = str(row["description"]).strip()
                if not quote or not description or page < 1 or line < 1:
                    raise ValueError("Cada movimiento requiere descripción, cita y localizador.")
                if page > len(source_pages):
                    raise ValueError("La evidencia cita una página fuera del original.")
                source_lines = source_pages[page - 1].splitlines()
                if line > len(source_lines) or source_lines[line - 1].strip() != quote:
                    raise ValueError("La cita no coincide íntegramente con la línea indicada del original.")
                source_row = next((candidate for candidate in source["rows"]
                    if candidate["page"] == page and candidate["line"] == line), None)
                if source_row is None:
                    raise ValueError("La cita no corresponde a una fila de movimiento reconocida en el original.")
                if (Decimal(source_row["amount"]) != value
                    or source_row["operation_date"] != op.isoformat()
                    or source_row["posting_date"] != post.isoformat()
                    or source_row["description"] != description):
                    raise ValueError("Importe, fechas o descripción no coinciden con la fila original citada.")
                if (page, line) in {(item["source_page"], item["source_line"]) for item in prepared}:
                    raise ValueError("Una misma fila documental no puede reutilizarse en varios movimientos.")
                if kind in INCREASE: net += value
                else: net -= value
                prepared.append(dict(row_id=_hash([identifier, page, line, index, kind, str(value)]),
                    operation_date=op.isoformat(), posting_date=post.isoformat(), kind=kind,
                    amount=str(value), description=description, locator=f"página {page}, línea {line}", quote=quote,
                    source_page=page, source_line=line))
            source_locators = {(row["page"], row["line"]) for row in source["rows"]}
            reviewed_locators = {(row["source_page"], row["source_line"]) for row in prepared}
            if reviewed_locators != source_locators:
                raise ValueError("El detalle revisado omite o duplica filas de movimiento reconocidas en el original.")
            if net != closing:
                raise ValueError("Saldo final no concilia con saldo inicial y movimientos revisados.")
            totals = review.get("published_totals") or {}
            for kind in {row["kind"] for row in prepared} | set(totals):
                total = totals.get(kind)
                if not isinstance(total, dict):
                    raise ValueError("Falta el total publicado y su evidencia para un componente del estado.")
                expected = sum((Decimal(row["amount"]) for row in prepared if row["kind"] == kind), Decimal(0))
                if Decimal(total.get("amount", "")) != expected:
                    raise ValueError("El detalle no coincide con el total publicado de " + kind + ".")
                page = int(total.get("page", 0)); line = int(total.get("line", 0)); quote = str(total.get("quote", "")).strip()
                if not quote or page < 1 or page > len(source_pages):
                    raise ValueError("Falta localizador para un total publicado.")
                cited = source_pages[page-1].splitlines()
                if line > len(cited) or cited[line-1].strip() != quote:
                    raise ValueError("La cita del total no coincide con la línea indicada del original.")
                if Decimal(total["amount"]) not in [amount(match.group(0)).copy_abs() for match in MONEY.finditer(quote)]:
                    raise ValueError("La cita del total no contiene el importe declarado.")
            if any(not date.fromisoformat(source["period_start"]) <= date.fromisoformat(row["posting_date"]) <= date.fromisoformat(source["period_end"]) for row in prepared):
                raise ValueError("Fecha de aplicación fuera del período: requiere revisión explícita.")
            plan.update(card_account=card_account, opening_balance=str(opening), closing_balance=str(closing), movements=prepared, issues=[])
            period_issue=self._card_period_issue(CARD_ACCOUNT_PREFIX+card_account,plan)
            if period_issue:
                raise ValueError(period_issue)
        except (InvalidOperation, KeyError, TypeError, ValueError) as error:
            plan["issues"] = [str(error) or "Revisión del estado Plata Crédito incompleta."]
        plan["can_confirm"] = not plan["issues"]
        plan["status"] = "ready" if plan["can_confirm"] else "blocked"
        plan["plan_hash"] = _hash(plan)
        return plan

    def _card_period_issue(self, account, plan):
        previous=self.db.execute("SELECT start,end,opening,closing FROM plata_credit_periods WHERE account=? ORDER BY start",(account,)).fetchall()
        for start,end,opening,closing in previous:
            if start<=plan["period_end"] and end>=plan["period_start"]:
                return "Período de tarjeta superpuesto; revisa duplicados o documentos sustituidos."
            if date.fromisoformat(end).toordinal()+1==date.fromisoformat(plan["period_start"]).toordinal() and Decimal(closing)!=Decimal(plan["opening_balance"]):
                return "Saldo inicial no coincide con el cierre de la tarjeta anterior."
            if date.fromisoformat(plan["period_end"]).toordinal()+1==date.fromisoformat(start).toordinal() and Decimal(plan["closing_balance"])!=Decimal(opening):
                return "Saldo final no coincide con la apertura de la tarjeta siguiente."
        return None

    def confirm(self, identifier, *, revision, plan_hash, review):
        with Inbox(self.inbox_path) as inbox:
            inbox.db.execute("BEGIN IMMEDIATE")
            try:
                doc = inbox.get(identifier)
                if type(revision) is not int or revision != doc["revision"]:
                    raise ValueError("Revisión del documento desactualizada.")
                duplicate = self.db.execute("SELECT plan_json FROM plata_credit_batches WHERE document_id=?", (identifier,)).fetchone()
                if duplicate:
                    return json.loads(duplicate[0]) | {"duplicate": True, "status": "imported", "can_confirm": False}
                content = inbox.original(identifier)
                pages=self._source_pages(doc,content)
                source = PlataCreditReader().read_pages(pages,identifier)
                plan = self._plan(doc, source, review, content)
                if not plan["can_confirm"]:
                    raise ValueError("La revisión de crédito está pendiente: " + "; ".join(plan["issues"]))
                if plan_hash != plan["plan_hash"]:
                    raise ValueError("El plan cambió; vuelve a prepararlo antes de confirmar.")
                if self.db.execute("SELECT 1 FROM plata_credit_batches WHERE document_id=?", (identifier,)).fetchone():
                    return json.loads(self.db.execute("SELECT plan_json FROM plata_credit_batches WHERE document_id=?", (identifier,)).fetchone()[0]) | {"duplicate": True, "status": "imported"}
                account = CARD_ACCOUNT_PREFIX + plan["card_account"]
                current_state = _hash(self.db.execute("SELECT account,start,end,opening,closing FROM plata_credit_periods ORDER BY account,start").fetchall())
                if plan.get("state_hash") != current_state:
                    raise ValueError("El libro de tarjeta cambió; prepara otra vez el plan.")
                period_issue=self._card_period_issue(account,plan)
                if period_issue:
                    raise ValueError(period_issue)
                self.db.execute("BEGIN IMMEDIATE")
                try:
                    self.db.execute("INSERT INTO plata_credit_periods VALUES(?,?,?,?,?,?)", (identifier, account, plan["period_start"], plan["period_end"], plan["opening_balance"], plan["closing_balance"]))
                    for row in plan["movements"]:
                        self.db.execute("INSERT INTO plata_credit_rows VALUES(?,?,?,?,?,?,?,?,?)", (row["row_id"], identifier, row["operation_date"], row["posting_date"], row["kind"], row["amount"], row["description"], row["locator"], row["quote"]))
                    self.db.execute("INSERT INTO plata_credit_batches(document_id,source_revision,plan_hash,plan_json) VALUES(?,?,?,?)", (identifier, revision, plan_hash, json.dumps(plan, ensure_ascii=False, sort_keys=True)))
                    self.db.execute("COMMIT")
                except BaseException:
                    self.db.execute("ROLLBACK")
                    raise
                return plan | {"status": "imported", "can_confirm": False, "duplicate": False}
            finally:
                inbox.db.rollback()

    def summary(self):
        accounts = []
        for account in [row[0] for row in self.db.execute("SELECT DISTINCT account FROM plata_credit_periods ORDER BY account")]:
            _, start, _, opening, _ = self.db.execute("SELECT account,start,end,opening,closing FROM plata_credit_periods WHERE account=? ORDER BY start LIMIT 1", (account,)).fetchone()
            _, _, end, _, closing = self.db.execute("SELECT account,start,end,opening,closing FROM plata_credit_periods WHERE account=? ORDER BY end DESC LIMIT 1", (account,)).fetchone()
            rows = self.db.execute("SELECT kind,amount FROM plata_credit_rows WHERE document_id IN (SELECT document_id FROM plata_credit_periods WHERE account=?)", (account,)).fetchall()
            sums = {kind: sum((Decimal(value) for row_kind, value in rows if row_kind == kind), Decimal(0)) for kind in KINDS}
            pending = sum(1 for kind, _ in rows if kind in ("other_charge", "other_credit", "unmapped"))
            card_account=account[len(CARD_ACCOUNT_PREFIX):] if account.startswith(CARD_ACCOUNT_PREFIX) else account
            accounts.append(dict(account="Plata Crédito · " + card_account, card_account=card_account, unit="MXN", liability=str(Decimal(closing)), period_start=start, through=end,
                purchases=str(sums["purchase"]), cash_advances=str(sums["cash_advance"]), interest=str(sums["interest"]),
                fees=str(sums["fee"]), taxes=str(sums["tax"]), payments=str(sums["payment"]), refunds=str(sums["refund"]),
                rewards=str(sums["reward"]), pending_categories=pending))
        payment_state=self.payment_overview()
        linked=sum(len(link.get("payments") or [link.get("payment")]) for link in payment_state["links"] if link["status"] == "linked")
        total_payments=self.db.execute("SELECT COUNT(*) FROM plata_credit_rows WHERE kind='payment'").fetchone()[0]
        unlinked=total_payments-linked
        return dict(accounts=accounts, documents=self.db.execute("SELECT COUNT(*) FROM plata_credit_batches").fetchone()[0],
            payments_linked=linked,payments_unlinked=unlinked,
            note="Pasivo de tarjeta separado de efectivo, inversiones y patrimonio invertido.")

    def payment_overview(self):
        """Lista pagos y retiros explícitos; nunca vincula por fecha o importe solos."""
        from .book import FinancialBook
        used_payments={r[0] for r in self.db.execute("SELECT payment_id FROM plata_credit_payment_links UNION SELECT payment_id FROM plata_credit_payment_group_payments")}
        used_cash={r[0] for r in self.db.execute("SELECT cash_movement_id FROM plata_credit_payment_links UNION SELECT cash_movement_id FROM plata_credit_payment_group_legs")}
        payments=[dict(id=r[0],document_id=r[1],operation_date=r[2],posting_date=r[3],amount=r[4],
            card_account=r[8][len(CARD_ACCOUNT_PREFIX):] if r[8].startswith(CARD_ACCOUNT_PREFIX) else r[8],
            description=r[5],evidence=dict(document_id=r[1],locator=r[6],quote=r[7]))
            for r in self.db.execute("SELECT r.row_id,r.document_id,r.operation_date,r.posting_date,r.amount,r.description,r.locator,r.quote,p.account FROM plata_credit_rows r JOIN plata_credit_periods p ON p.document_id=r.document_id WHERE r.kind='payment' ORDER BY r.posting_date,r.row_id") if r[0] not in used_payments]
        with FinancialBook(self.inbox_path) as book:
            records={m["id"]:m for (payload,) in book.db.execute("SELECT plan_json FROM book_batches") for m in json.loads(payload).get("movements",[])}
            cash=[]
            for identifier,(version,movement) in book.store._current().items():
                record=records.get(identifier,{})
                evidence=dict(document_id=movement.evidence.document_id,locator=movement.evidence.locator)
                if (movement.kind==Kind.WITHDRAWAL and movement.unit=="MXN" and record.get("lane")=="debit"
                    and identifier not in used_cash and record.get("evidence")==evidence):
                    cash.append(dict(id=identifier,account=movement.account,unit=movement.unit,amount=str(movement.amount),
                        effective_date=movement.effective_date.isoformat(),description=record.get("description",""),category=record.get("category"),
                        evidence=dict(document_id=movement.evidence.document_id,locator=movement.evidence.locator),version=version))
            def current_cash(expected):
                identifier=expected.get("id")
                actual_pair=book.store._current().get(identifier)
                actual=actual_pair[1] if actual_pair else None
                record=records.get(identifier,{})
                if (not actual or actual.kind!=Kind.WITHDRAWAL or
                    record.get("evidence")!=dict(document_id=actual.evidence.document_id,locator=actual.evidence.locator)):
                    return None
                snapshot=dict(id=identifier,account=actual.account,unit=actual.unit,amount=str(actual.amount),
                    effective_date=actual.effective_date.isoformat(),description=record.get("description",""),category=record.get("category"),
                    evidence=dict(document_id=actual.evidence.document_id,locator=actual.evidence.locator),version=actual_pair[0])
                fields=("id","account","unit","amount","effective_date","description","category","evidence","version")
                return snapshot if all(snapshot.get(field)==expected.get(field) for field in fields) else None
            links=[]
            saved_plans=[json.loads(row[0]) for row in self.db.execute("SELECT plan_json FROM plata_credit_payment_links ORDER BY created_at,payment_id")]
            saved_plans.extend(json.loads(row[0]) for row in self.db.execute("SELECT plan_json FROM plata_credit_payment_groups ORDER BY created_at,group_id"))
            for saved in saved_plans:
                for payment in saved.get("payments") or [saved.get("payment") or {}]:
                    period=self.db.execute("SELECT account FROM plata_credit_periods WHERE document_id=?",(payment.get("document_id"),)).fetchone()
                    if period:
                        account=period[0]
                        payment["card_account"]=account[len(CARD_ACCOUNT_PREFIX):] if account.startswith(CARD_ACCOUNT_PREFIX) else account
                expected_cash=saved.get("cash_withdrawals") or [saved.get("cash_withdrawal") or {}]
                current=[current_cash(expected) for expected in expected_cash]
                valid=bool(expected_cash) and all(item is not None for item in current)
                links.append(saved | dict(status="linked" if valid else "pending",
                    pending_reason=None if valid else "Uno o más retiros cambiaron o ya no coinciden con la evidencia confirmada; revisa el vínculo.",
                    current_cash_withdrawals=current,
                    current_cash_withdrawal=current[0] if len(current)==1 else None))
        return dict(payments=payments,cash_withdrawals=cash,links=links,
            note="Selecciona el original de tarjeta y cada evidencia bancaria. El vínculo manual no reclasifica ni cambia saldos de efectivo o inversión.")

    def payment_plan(self,payment_id=None,cash_movement_id=None,*,payment_ids=None,cash_movement_ids=None,ownership_confirmed=False,relationship_confirmed=False):
        from .book import FinancialBook
        if payment_ids is None:
            selected_payment_ids=[payment_id] if isinstance(payment_id,str) else []
        else:
            if not isinstance(payment_ids,list) or any(not isinstance(item,str) for item in payment_ids):
                raise ValueError("Selecciona una lista válida de pagos de tarjeta.")
            selected_payment_ids=sorted(payment_ids)
        if not selected_payment_ids or len(selected_payment_ids)>10 or len(set(selected_payment_ids))!=len(selected_payment_ids):
            raise ValueError("Selecciona entre uno y diez pagos distintos, sin repetir movimientos.")
        if cash_movement_ids is None:
            cash_ids=[cash_movement_id] if isinstance(cash_movement_id,str) else []
        else:
            if not isinstance(cash_movement_ids,list) or any(not isinstance(item,str) for item in cash_movement_ids):
                raise ValueError("Selecciona una lista válida de retiros bancarios.")
            cash_ids=sorted(cash_movement_ids)
        if not cash_ids or len(cash_ids)>10 or len(set(cash_ids))!=len(cash_ids):
            raise ValueError("Selecciona entre uno y diez retiros distintos, sin repetir patas.")
        payment_id=selected_payment_ids[0]
        plan=dict(status="blocked",can_confirm=False,issues=[],ownership_confirmed=ownership_confirmed is True,
            relationship_confirmed=relationship_confirmed is True)
        legacy=self.db.execute("SELECT payment_id,cash_movement_id,plan_hash,plan_json FROM plata_credit_payment_links WHERE payment_id IN (%s) OR cash_movement_id IN (%s)" % (",".join("?" for _ in selected_payment_ids),",".join("?" for _ in cash_ids)),(*selected_payment_ids,*cash_ids)).fetchall()
        group_rows=self.db.execute("SELECT DISTINCT g.group_id,g.payment_id,g.plan_hash,g.plan_json FROM plata_credit_payment_groups g JOIN plata_credit_payment_group_payments p ON p.group_id=g.group_id WHERE p.payment_id IN (%s)" % ",".join("?" for _ in selected_payment_ids),selected_payment_ids).fetchall()
        used_legs={r[0] for r in self.db.execute("SELECT cash_movement_id FROM plata_credit_payment_group_legs WHERE cash_movement_id IN (%s)" % ",".join("?" for _ in cash_ids),cash_ids)}
        exact=next((item for item in legacy if item[0]==payment_id and item[1]==cash_ids[0]),None) if len(selected_payment_ids)==1 and len(cash_ids)==1 else None
        group=group_rows[0] if len(group_rows)==1 else None
        if exact or group:
            stored=json.loads(exact[3] if exact else group[3])
            stored_ids=sorted(c["id"] for c in (stored.get("cash_withdrawals") or [stored.get("cash_withdrawal") or {}]))
            stored_payment_ids=sorted(stored.get("payment_ids") or [stored.get("payment",{}).get("id")])
            if stored_ids!=cash_ids or stored_payment_ids!=selected_payment_ids:
                plan["issues"].append("Uno o más pagos ya tienen un vínculo con otra selección de patas.")
                return plan
            current=next((item for item in self.payment_overview()["links"] if set(selected_payment_ids)=={p.get("id") for p in (item.get("payments") or [item.get("payment")]) if p}),None)
            if current and current["status"] == "linked":
                return stored|dict(status="linked",can_confirm=False,duplicate=True)
            return stored|dict(status="pending",can_confirm=False,duplicate=False,
                issues=["Uno o más retiros cambiaron desde el vínculo guardado; requiere revisión y conserva su auditoría."])
        rows=[]
        for selected_id in selected_payment_ids:
            row=self.db.execute("SELECT r.row_id,r.document_id,r.operation_date,r.posting_date,r.kind,r.amount,r.description,r.locator,r.quote,p.account FROM plata_credit_rows r JOIN plata_credit_periods p ON p.document_id=r.document_id WHERE r.row_id=?",(selected_id,)).fetchone()
            if not row or row[4]!="payment":raise ValueError("Selecciona solo pagos de tarjeta importados.")
            rows.append(row)
        if len({row[1] for row in rows})!=1:
            raise ValueError("No mezcles pagos de estados de cuenta o cortes distintos.")
        with FinancialBook(self.inbox_path) as book:
            source_records={m["id"]:m for (payload,) in book.db.execute("SELECT plan_json FROM book_batches") for m in json.loads(payload).get("movements",[])}
            book_state=book._state_hash()
        used_cash={item[1] for item in legacy}|used_legs
        used_payment=bool(legacy or group_rows)
        cash=[]; cash_total=Decimal(0)
        for identifier in cash_ids:
            selected=self.store._current().get(identifier)
            source=source_records.get(identifier)
            if not selected:raise ValueError("Retiro bancario no encontrado; actualiza el libro.")
            version,movement=selected
            if not source:raise ValueError("El retiro no conserva plan y evidencia confirmados.")
            cash.append(dict(id=identifier,account=movement.account,unit=movement.unit,amount=str(movement.amount),
                effective_date=movement.effective_date.isoformat(),description=source.get("description",""),category=source.get("category"),
                evidence=dict(document_id=movement.evidence.document_id,locator=movement.evidence.locator),version=version))
            cash_total+=movement.amount
        payments=[dict(id=row[0],document_id=row[1],operation_date=row[2],posting_date=row[3],unit="MXN",amount=row[5],
            card_account=row[9][len(CARD_ACCOUNT_PREFIX):] if row[9].startswith(CARD_ACCOUNT_PREFIX) else row[9],
            description=row[6],evidence=dict(document_id=row[1],locator=row[7],quote=row[8])) for row in rows]
        payment_total=sum((Decimal(item["amount"]) for item in payments),Decimal(0))
        plan.update(payment=payments[0] if len(payments)==1 else None,payments=payments,payment_ids=selected_payment_ids,
            payment_total=str(payment_total),cash_withdrawal=cash[0] if len(cash)==1 else None,cash_withdrawals=cash,
            state_hash=_hash([self.db.execute("SELECT account,start,end,opening,closing FROM plata_credit_periods ORDER BY account,start").fetchall(),book_state]))
        if any(self.store._current()[identifier][1].kind!=Kind.WITHDRAWAL
            or self.store._current()[identifier][1].unit!="MXN"
            or source_records[identifier].get("lane")!="debit"
            or source_records[identifier].get("evidence")!=dict(document_id=self.store._current()[identifier][1].evidence.document_id,locator=self.store._current()[identifier][1].evidence.locator)
            for identifier in cash_ids) or cash_total!=payment_total:
            plan["issues"].append("Incompatible: selecciona retiros bancarios de débito en MXN cuya suma Decimal iguale los pagos seleccionados de tarjeta.")
        if used_payment or used_cash.intersection(cash_ids):
            plan["issues"].append("Una pata ya está conciliada con otro vínculo y no se puede reutilizar.")
        if ownership_confirmed is not True:plan["issues"].append("Confirma que reconoces ambas cuentas y todas las evidencias seleccionadas.")
        if relationship_confirmed is not True:plan["issues"].append("Confirma tras revisar los originales que los retiros pagaron los movimientos seleccionados de tarjeta.")
        if not plan["issues"]:plan.update(status="ready",can_confirm=True)
        plan["plan_hash"]=_hash(plan)
        return plan

    def confirm_payment_link(self,payment_id=None,cash_movement_id=None,*,payment_ids=None,cash_movement_ids=None,ownership_confirmed=False,relationship_confirmed=False,plan_hash):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            plan=self.payment_plan(payment_id,cash_movement_id,payment_ids=payment_ids,cash_movement_ids=cash_movement_ids,ownership_confirmed=ownership_confirmed,relationship_confirmed=relationship_confirmed)
            if plan.get("duplicate"):
                if plan.get("plan_hash") != plan_hash:
                    raise ValueError("La clave de idempotencia no coincide con el vínculo original.")
                self.db.execute("COMMIT")
                return plan
            if not plan["can_confirm"] or plan["plan_hash"]!=plan_hash:raise ValueError("El plan o el libro cambió; revisa ambas patas y prepara de nuevo.")
            cash_ids=sorted(c["id"] for c in plan["cash_withdrawals"])
            payload=json.dumps(plan,ensure_ascii=False,sort_keys=True)
            payment_ids=plan["payment_ids"]
            if len(payment_ids)==1 and len(cash_ids)==1:
                self.db.execute("INSERT INTO plata_credit_payment_links(payment_id,cash_movement_id,plan_hash,plan_json) VALUES(?,?,?,?)",(payment_ids[0],cash_ids[0],plan_hash,payload))
            else:
                group_id=_hash([payment_ids,cash_ids,plan_hash])
                self.db.execute("INSERT INTO plata_credit_payment_groups(group_id,payment_id,plan_hash,plan_json) VALUES(?,?,?,?)",(group_id,payment_ids[0],plan_hash,payload))
                self.db.executemany("INSERT INTO plata_credit_payment_group_payments(group_id,payment_id) VALUES(?,?)",[(group_id,identifier) for identifier in payment_ids])
                self.db.executemany("INSERT INTO plata_credit_payment_group_legs(group_id,cash_movement_id) VALUES(?,?)",[(group_id,identifier) for identifier in cash_ids])
            self.db.execute("COMMIT")
            return plan|dict(status="linked",can_confirm=False)
        except BaseException:
            if self.db.in_transaction:self.db.execute("ROLLBACK")
            raise
