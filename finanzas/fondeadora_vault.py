"""Revisión explícita de extractos de Bóveda; ningún valor se infiere del OCR."""
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import re

from .fondeadora import money
from .ledger import Evidence, Kind, Movement, Origin, _sum
from .readers import ReaderError, fold, parse_date, periods
from .storage import movement_id
from .intake import plain
from .book import _hash


_LOCATOR = re.compile(r"pagina\s+(\d+),\s*linea\s+(\d+)", re.I)
_AMOUNT = re.compile(r"[-−]?\s*\$\s*\d[\d, ]*\.\s*\d\s*\d(?!\d)")
_DATE = re.compile(r"(?<!\d)(?:\d{4}-\d{2}-\d{2}|\d{1,2}[/. -]\d{1,2}[/. -]\d{2,4})(?!\d)")
_WITHHOLDING_WORD = re.compile(r"\b(?:retencion(?:es)?|retenid[oa]s?|withheld|withholding)\b")
_ISR_MARKER = re.compile(r"\b(?:isr|impuesto sobre la renta|income tax)\b")
_OTHER_TAX = re.compile(r"\b(?:iva|impuesto al valor agregado|vat|impuesto sobre nomina|impuesto predial)\b")
_WITHHOLDING_REFUND = re.compile(r"\b(?:devolucion(?:es)?|devuelt[oa]s?|reintegro(?:s)?|reintegrad[oa]s?|reembolso(?:s)?|bonificacion(?:es)?|bonificad[oa]s?|cancelacion(?:es)?|cancelad[oa]s?|reversion(?:es)?|reverso(?:s)?|refund(?:ed|s)?|reversal(?:s)?|cancel(?:led|ed|s)?|returned)\b")
_UNREALIZED = re.compile(r"\b(?:estimad[oa]s?|proyectad[oa]s?|previst[oa]s?|esperad[oa]s?|al vencimiento|por cobrar|no cobrados?|pendiente de cobro)\b")
_INTEREST_REVERSAL = re.compile(r"\b(?:revers(?:o|a|ion|iones)|cancelacion(?:es)?|cancelad[oa]s?|anulacion(?:es)?|anulad[oa]s?|devolucion(?:es)?|reintegro(?:s)?|refund(?:ed|s)?|reversal(?:s)?|chargeback)\b")
_CAPITAL_REVERSAL = re.compile(r"\b(?:cancelacion(?:es)?|cancelad[oa]s?|anulacion(?:es)?|anulad[oa]s?|devolucion(?:es)?|devuelt[oa]s?|reversion(?:es)?|reverso(?:s)?|reembolso(?:s)?|refund(?:ed|s)?|reversal(?:s)?|returned)\b")
_DEBIT_KINDS = {"principal_out", "withholding"}
_KINDS = {
    "principal_in": (Kind.CONTRIBUTION, Origin.UNKNOWN, ("aportacion", "deposito", "abono", "capital aportado")),
    "principal_out": (Kind.WITHDRAWAL, Origin.UNKNOWN, ("retiro", "disposicion", "capital retirado")),
    "interest": (Kind.INTEREST, None, ("interes", "rendimiento", "ganancia")),
    "withholding": (Kind.WITHHOLDING, None, ("isr", "retencion", "impuesto retenido")),
}


def _source_lines(doc, content):
    if content.startswith(b"%PDF-"):
        from io import BytesIO
        from pypdf import PdfReader
        pdf = PdfReader(BytesIO(content))
        pages = [tuple((page.extract_text() or "").splitlines()) for page in pdf.pages]
        return pages
    view = doc["result"].get("views", {}).get("investments", {})
    data = view.get("data", {})
    lines = data.get("evidence", {}).get("lines", [])
    return [tuple(str(row.get("text", "")) for row in lines)] if lines else []


def _canonical_reference(value):
    return " ".join(fold(str(value or "")).split()).strip(" .,:;#")


def _source_references(source):
    found = {"product": set(), "account": set(), "generic": set()}
    for page in source:
        for line in page:
            match = re.search(r"\breferencia(?:\s+de\s+(?P<scope>producto|cuenta|inversion))?\s*[:#]?\s*(?P<value>.+?)\s*$", line, re.I)
            if match:
                value = match.group("value").strip().strip(" .,:;#")
                if value:
                    scope = (match.group("scope") or "generic").casefold()
                    found["product" if scope == "producto" else "account" if scope == "cuenta" else "generic"].add(value)
    # Si el documento distingue referencia de producto, una referencia de cuenta
    # no puede sustituirla para construir la identidad del producto.
    return found["product"] or found["account"] or found["generic"]


def reference_matches(review, source):
    requested = _canonical_reference(review.get("account_reference"))
    return bool(requested) and any(requested == _canonical_reference(value) for value in _source_references(source))


def _product_identity(review, source):
    product_input = str(review.get("product_name") or "").strip()
    requested_reference = str(review.get("account_reference") or "").strip()
    references = _source_references(source)
    reference = next((value for value in references
                      if _canonical_reference(value) == _canonical_reference(requested_reference)), "")
    product_lines = sorted({line.strip() for page in source for line in page
                            if product_input and fold(product_input) in fold(line)})
    labels = []
    for line in product_lines:
        match = re.search(r"apartado\s+a\s+\d+\s+d[ií]as(?:\s+[A-Z0-9][A-Z0-9 _.-]*)?|b[oó]veda(?:\s+metal)?", line, re.I)
        labels.append(match.group(0).strip() if match else line)
    product = min(set(labels), key=lambda value: (len(value), fold(value))) if labels else product_input
    # La identidad siempre proviene del valor completo publicado, nunca del fragmento transcrito.
    canonical_reference = _canonical_reference(reference)
    account_hash = sha256(("fondeadora-vault:" + canonical_reference + ":" + fold(product)).encode()).hexdigest()
    account = "fondeadora:" + account_hash
    return product_input, reference, product_lines, product, account


def _product_evidence_lines(product_lines, source):
    """Return source coordinates in the selected product section only."""
    starts = []
    for page_no, page in enumerate(source, 1):
        for line_no, line in enumerate(page, 1):
            if line.strip() in product_lines:
                starts.append((page_no, line_no))
    if not starts:
        return set()
    start_page, start_line = min(starts)
    coordinates = set()
    active = False
    for page_no, page in enumerate(source, 1):
        for line_no, line in enumerate(page, 1):
            if (page_no, line_no) == (start_page, start_line):
                active = True
            elif active and re.match(r"\s*producto\s+", line, re.I):
                active = False
            if active:
                coordinates.add((page_no, line_no))
    return coordinates


def _product_evidence_lines_for_name(product_name, source):
    target = fold(str(product_name or "")).strip()
    matching = {line.strip() for page in source for line in page
                if target and target in fold(line)}
    return _product_evidence_lines(matching, source)


def _review_locators(review):
    found = set()
    if not isinstance(review, dict):
        return found
    items = [review.get(field) for field in ("opening", "closing", "interest_total", "withholding_total")]
    items.extend(review.get("rows", []) if isinstance(review.get("rows"), list) else [])
    for item in items:
        if isinstance(item, dict):
            match = _LOCATOR.fullmatch(fold(str(item.get("locator") or "")))
            if match:
                found.add("pagina %s, linea %s" % tuple(map(int, match.groups())))
    return found


def _previous_product_locators(book, identifier, source, product_name=None):
    existing = book._existing(identifier) or {}
    locators = set()
    products = list(existing.get("vault_products", []))
    products.extend(item for item in existing.get("components", [])
                    if isinstance(item, dict) and str(item.get("key", "")).startswith("fondeadora:vault:"))
    for product in products:
        review = product.get("evidence_review") or {}
        stored_name = product.get("product_name") or review.get("product_name") or product.get("plan", {}).get("evidence_review", {}).get("product_name")
        if fold(str(stored_name or "")) == fold(str(product_name or "")):
            continue
        locators.update(_review_locators(review))
        locators.update(_review_locators(product.get("plan", {}).get("evidence_review")))
    return locators


def _product_review_locators_from_plan(plan):
    evidence = plan.get("evidence_review") if isinstance(plan, dict) else None
    return _review_locators(evidence)


def product_key(review, source):
    _, _, _, _, account = _product_identity(review, source)
    period_start = str(review.get("period_start") or "")
    period_end = str(review.get("period_end") or "")
    identity = sha256(f"{account}:{period_start}:{period_end}".encode()).hexdigest()
    return account, "vault:" + identity


def _checked_evidence(item, source, label, *, category=None, require_total=False, allowed_lines=None):
    if not isinstance(item, dict):
        raise ValueError(f"Falta evidencia para {label}.")
    locator = item.get("locator")
    match = _LOCATOR.fullmatch(fold(str(locator or "")))
    quote = str(item.get("quote") or "").strip()
    if not match or not quote:
        raise ValueError(f"{label}: requiere cita y localizador pagina N, linea M.")
    page, line = map(int, match.groups())
    if allowed_lines is not None and (page, line) not in allowed_lines:
        raise ValueError(f"{label}: la evidencia no pertenece a la sección del producto seleccionado; permanece pendiente.")
    if page < 1 or page > len(source) or line < 1 or line > len(source[page - 1]):
        raise ValueError(f"{label}: localizador fuera del documento.")
    printed = source[page - 1][line - 1]
    if fold(quote) not in fold(printed):
        raise ValueError(f"{label}: la cita no coincide con el original en {locator}.")
    if _UNREALIZED.search(fold(printed)):
        raise ValueError(f"{label}: importe estimado, proyectado o aún no cobrado; permanece pendiente y no crea movimientos efectivos.")
    amount_text = item.get("amount")
    if not isinstance(amount_text, str) or not amount_text.strip():
        raise ValueError(f"{label}: importe Decimal explícito requerido.")
    try:
        amount = Decimal(amount_text)
    except InvalidOperation as error:
        raise ValueError(f"{label}: importe Decimal inválido.") from error
    if not amount.is_finite() or amount < 0:
        raise ValueError(f"{label}: importe positivo y finito requerido.")
    printed_amounts = [money(value) for value in _AMOUNT.findall(printed)]
    if len(printed_amounts) != 1 or amount != abs(printed_amounts[0]):
        raise ValueError(f"{label}: importe no aparece en la evidencia citada.")
    if category not in _DEBIT_KINDS and printed_amounts[0] < 0:
        raise ValueError(f"{label}: el signo impreso contradice el concepto; permanece pendiente.")
    folded_quote = fold(quote)
    if label == "saldo inicial" and not any(word in folded_quote for word in ("saldo inicial", "saldo al inicio", "capital inicial")):
        raise ValueError("saldo inicial: la cita no identifica ese concepto explícitamente.")
    if label == "saldo final" and not any(word in folded_quote for word in ("saldo final", "saldo al cierre", "capital final")):
        raise ValueError("saldo final: la cita no identifica ese concepto explícitamente.")
    if category == "interest":
        folded_printed = fold(printed)
        if _INTEREST_REVERSAL.search(folded_printed) or _INTEREST_REVERSAL.search(folded_quote):
            raise ValueError(f"{label}: reverso o cancelación de rendimiento no soportado como cobro; permanece pendiente.")
        net_pattern = r"\b(?:net[oa]s?|despues de (?:impuestos|retenciones)|libre de (?:impuestos|isr))\b"
        if re.search(net_pattern, folded_printed) or re.search(net_pattern, folded_quote):
            raise ValueError(f"{label}: evidencia neta o contradictoria no acredita rendimiento bruto.")
        gross_terms = r"(?:interes(?:es)?|interest(?:s)?|rendimientos?|ganancias?)"
        gross_pattern = rf"\b{gross_terms}\s+(?:brut[oa]s?|gross)\b|\b(?:brut[oa]s?|gross)\s+{gross_terms}\b"
        if not re.search(gross_pattern, folded_quote):
            raise ValueError(f"{label}: falta identificar expresamente el rendimiento bruto; evidencia ambigua pendiente.")
    if category == "withholding":
        folded_printed = fold(printed)
        if (_WITHHOLDING_REFUND.search(folded_printed) or _WITHHOLDING_REFUND.search(folded_quote)):
            raise ValueError(f"{label}: devolución o cancelación de ISR no acredita una retención pagada.")
        if _OTHER_TAX.search(folded_printed) or not _ISR_MARKER.search(folded_printed) or not _ISR_MARKER.search(folded_quote):
            raise ValueError(f"{label}: la evidencia no identifica una retención de ISR; otros impuestos quedan pendientes.")
        if not _WITHHOLDING_WORD.search(folded_printed) or not _WITHHOLDING_WORD.search(folded_quote):
            raise ValueError(f"{label}: se requiere evidencia explícita de ISR retenido; una cita abreviada es ambigua.")
    if category in ("principal_in", "principal_out") and _CAPITAL_REVERSAL.search(fold(printed)):
        raise ValueError(f"{label}: cancelación, reverso o devolución de capital no soportado; permanece pendiente.")
    if require_total:
        if not re.search(r"\b(?:total(?:es)?|acumulad[oa]|del periodo|del mes)\b", folded_quote):
            raise ValueError(f"{label}: cita un movimiento individual, no un total publicado.")
    if category:
        category_hits = [name for name, (_, _, words) in _KINDS.items()
                         if any(word in folded_quote for word in words)]
        if category not in category_hits or len(category_hits) != 1:
            raise ValueError(f"{label}: concepto no acreditado o ambiguo; permanece pendiente.")
    return amount, f"pagina {page}, linea {line}"


def prepare(book, doc, content, review=None):
    identifier = doc["id"]
    plan = dict(document_id=identifier, institution="fondeadora", revision=doc["revision"],
        status="blocked", can_confirm=False, issues=[], warnings=[], periods=[], movements=[],
        transfers=[], product="Bóveda/Apartados", manual_review_required=True)
    if not isinstance(review, dict) or review.get("intent") != "investment_statement":
        plan["issues"].append("Prepara una revisión de Bóveda/Apartados con producto, período, saldos, componentes y citas exactas del original.")
        return plan, ()
    source = _source_lines(doc, content)
    if not source or not any(line.strip() for page in source for line in page):
        plan["issues"].append("No hay texto PDF/OCR local que pueda contrastarse; conserva el original y deja el producto pendiente.")
        return plan, ()
    text = "\n".join(line for page in source for line in page)
    product_input, account_reference, product_lines, product, account = _product_identity(review, source)
    allowed_lines = _product_evidence_lines_for_name(product_input, source)
    if not product_lines:
        plan["issues"].append("El producto debe copiarse de forma explícita desde el documento.")
    if not allowed_lines:
        plan["issues"].append("No se pudo delimitar la sección documental del producto seleccionado.")
    used_locators = _previous_product_locators(book, identifier, source, product)
    reused_locators = used_locators & _review_locators(review)
    if reused_locators:
        plan["issues"].append("La evidencia ya fue consumida por otro producto del mismo original; selecciona las líneas propias de esta sección.")
    if not reference_matches(review, source):
        plan["issues"].append("La referencia completa debe coincidir con la publicada; una abreviación no identifica la cuenta.")
    if not review.get("ownership_confirmed") is True:
        plan["issues"].append("Confirma manualmente que el producto corresponde a una cuenta propia.")
    if review.get("complete_review") is not True:
        plan["issues"].append("Confirma que revisaste todas las filas monetarias del producto y período.")
    currency_markers = set(re.findall(r"\b(MXN|USD|EUR|GBP|JPY|CAD)\b", text, re.I))
    if re.search(r"\bpesos\s+mexicanos\b|\bmoneda\s+nacional\b", fold(text)):
        currency_markers.add("MXN")
    currency_markers = {marker.upper() for marker in currency_markers}
    if currency_markers != {"MXN"}:
        plan["issues"].append("La moneda del producto no está acreditada en el documento.")
    ranges = periods(text)
    if len(ranges) != 1:
        plan["issues"].append("El período del producto no está identificado de forma única en el documento.")
    try:
        start, end = date.fromisoformat(review["period_start"]), date.fromisoformat(review["period_end"])
        if end < start or len(ranges) != 1 or ranges[0] != (start, end):
            raise ValueError
    except (KeyError, TypeError, ValueError):
        plan["issues"].append("El período indicado debe coincidir exactamente con el rango impreso.")
        start = end = None
    if plan["issues"]:
        return plan, ()

    balances = {}
    for field, label, category in (("opening", "saldo inicial", None), ("closing", "saldo final", None),
                                   ("interest_total", "rendimiento bruto total", "interest"),
                                   ("withholding_total", "retención total", "withholding")):
        try:
            balances[field] = _checked_evidence(review.get(field), source, label, category=category,
                                                require_total=field in ("interest_total", "withholding_total"),
                                                allowed_lines=allowed_lines)
        except ValueError as error:
            plan["issues"].append(str(error))
    if plan["issues"]:
        return plan, ()

    rows = review.get("rows")
    if not isinstance(rows, list) or not rows:
        plan["issues"].append("Incluye cada movimiento del período con tipo, fecha, importe y localizador; no se interpreta una lista ausente como cero.")
        return plan, ()
    movements, records, seen = [], [], set()
    totals = {kind: [] for kind in _KINDS}
    account, plan["product_key"] = product_key(review, source)
    plan["component_key"] = "fondeadora:" + plan["product_key"]
    for row in rows:
        kind_name = row.get("kind") if isinstance(row, dict) else None
        if kind_name not in _KINDS:
            plan["issues"].append("Tipo de movimiento de Bóveda no soportado; queda pendiente.")
            continue
        try:
            amount, locator = _checked_evidence(row, source, kind_name, category=kind_name,
                                                allowed_lines=allowed_lines)
            when = date.fromisoformat(row["effective_date"])
            match = _LOCATOR.fullmatch(fold(row["locator"]))
            page, line = map(int, match.groups())
            printed = source[page - 1][line - 1]
            dates = set(_DATE.findall(printed))
            parsed_dates = set()
            for value in dates:
                try:
                    parsed_dates.add(date.fromisoformat(value) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) else parse_date(value))
                except ValueError:
                    continue
            if when not in parsed_dates:
                raise ValueError("La fecha efectiva no coincide con la fila citada.")
            if not start <= when <= end:
                raise ValueError("La fecha de movimiento queda fuera del período.")
            if locator in seen:
                raise ValueError("La fila de evidencia se reutilizó; no se duplica.")
            seen.add(locator)
            ledger_kind, origin, _ = _KINDS[kind_name]
            reference = "document:" + identifier + ":" + locator
            movement = Movement(movement_id("fondeadora", account, reference), account, "MXN", when,
                ledger_kind, amount, Evidence(identifier, locator), origin)
            movements.append(movement)
            totals[kind_name].append(amount)
            records.append(plain(movement) | dict(institution="fondeadora", lane="investments", product_name=product,
                category=kind_name, description=str(row.get("quote", ""))))
        except (KeyError, TypeError, ValueError) as error:
            plan["issues"].append(f"Fila Bóveda inválida: {error}")
    if plan["issues"]:
        return plan, ()
    interest, tax = balances["interest_total"][0], balances["withholding_total"][0]
    if _sum(totals["interest"]) != interest or _sum(totals["withholding"]) != tax:
        plan["issues"].append("Las filas de rendimiento/retención no coinciden con sus totales explícitos; no se asignan diferencias.")
    initial, final = balances["opening"][0], balances["closing"][0]
    calculated = _sum((initial, *totals["principal_in"], *totals["interest"],
        *(amount.copy_negate() for amount in totals["principal_out"]),
        *(amount.copy_negate() for amount in totals["withholding"])))
    if calculated != final:
        plan["issues"].append("Capital + rendimiento - retiros - retención no reconstruye el saldo final exacto.")
    if not totals["withholding"] and tax == 0:
        item = review["withholding_total"]
        _, locator = _checked_evidence(item, source, "retención cero", category="withholding")
        movements.append(Movement(movement_id("fondeadora", account,
            "document:" + identifier + ":withholding-zero"), account, "MXN", end,
            Kind.WITHHOLDING, Decimal("0"), Evidence(identifier, locator)))
        records.append(plain(movements[-1]) | dict(lane="investments", product_name=product,
            category="withholding", description="ISR cero explícito en documento"))
    product_identity = account.rsplit(":", 1)[1]
    period = dict(document_id=identifier, lane="investments:" + product_identity, account=account, unit="MXN",
        start=str(start), end=str(end), initial=str(initial), final=str(final),
        institution="fondeadora", product_name=product)
    plan["evidence_review"] = dict(
        product_name=product_input, account_reference=account_reference,
        account_reference_canonical=_canonical_reference(account_reference),
        period_start=str(start), period_end=str(end), currency="MXN",
        ownership_confirmed=True, complete_review=True,
        components={field: {key: review[field][key] for key in ("amount", "quote", "locator")} for field in ("opening", "closing", "interest_total", "withholding_total")},
        rows=[{key: row[key] for key in ("kind", "effective_date", "amount", "quote", "locator")} for row in rows])
    plan["periods"].append(period)
    book._check_period(plan, period, label="Bóveda/Apartados Fondeadora")
    plan["movements"] = records
    plan["warnings"].extend([
        "Cada valor se transcribió desde una cita del PDF/OCR local y requiere revisión del original.",
        "Capital conserva origen pendiente y no se cuenta como aportación externa; sin una pareja seleccionada no se afirma un traspaso propio.",
        "Rendimiento bruto e ISR se registran por separado solo cuando sus filas y totales explícitos concilian.",
        "Las tasas, condiciones y productos no impresos no se completan; el saldo solo cubre el período documentado."])
    plan["issues"] = list(dict.fromkeys(plan["issues"]))
    if not plan["issues"]:
        plan.update(status="ready", can_confirm=True)
    plan["state_hash"] = book._state_hash()
    plan["plan_hash"] = _hash(plan)
    return plan, tuple(movements)
