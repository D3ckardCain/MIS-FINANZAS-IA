"""Condiciones históricas públicas; no consulta red ni calcula rendimientos."""
from dataclasses import asdict, dataclass, replace
from datetime import date
from decimal import Decimal


SOURCE_URL_PERSONAL = "https://supertasas.com/costosycomisiones-04-26.pdf#page=15"
SOURCE_URL = "https://supertasas.com/costosycomisiones-04-26.pdf#page=16"
SOURCE_ORGANIZATION = "Crediclub S.A. de C.V., S.F.P."
PRODUCT = "supertasas_empresarial"
PRODUCT_PERSONAL = "supertasas_personal"
SEGMENT = "persona_moral"
VALID_FROM = date(2026, 4, 1)
VALID_TO = date(2026, 4, 30)
MIN_AMOUNT = Decimal("1")
MAX_BALANCE_PER_CLIENT = Decimal("8000000")


@dataclass(frozen=True)
class RateCondition:
    product_id: str
    product_name: str
    customer_segment: str
    currency: str
    valid_from: date
    valid_to: date
    calculated_on: date
    term_days: int | None
    payout_mode: str
    annual_rate: Decimal
    gat_nominal: Decimal
    gat_real: Decimal
    min_amount: Decimal
    max_balance_per_client: Decimal
    commission: Decimal
    commission_conditions: str
    before_tax: bool
    conditions: str
    source_organization: str
    source_url: str
    source_page: int


_COMMON = dict(
    product_id=PRODUCT,
    product_name="Crediclub SuperTasas.com Empresarial",
    customer_segment=SEGMENT,
    currency="MXN",
    valid_from=VALID_FROM,
    valid_to=VALID_TO,
    calculated_on=date(2026, 4, 1),
    min_amount=MIN_AMOUNT,
    max_balance_per_client=MAX_BALANCE_PER_CLIENT,
    commission=Decimal("0"),
    commission_conditions="La ficha no prevé comisión del producto.",
    before_tax=True,
    conditions=("Captación para persona moral; mínimo 1 MXN, saldo máximo de 8,000,000 MXN por cliente. "
                "Tasa fija una vez contratado; nuevas ofertas pueden cambiar. Sin comisión en la ficha citada."),
    source_organization=SOURCE_ORGANIZATION,
    source_url=SOURCE_URL,
    source_page=16,
)


_BUSINESS_CONDITIONS = (
    RateCondition(**_COMMON, term_days=364, payout_mode="source_unspecified", annual_rate=Decimal("9.00"), gat_nominal=Decimal("9.00"), gat_real=Decimal("5.06")),
    RateCondition(**_COMMON, term_days=364, payout_mode="every_28_days", annual_rate=Decimal("8.40"), gat_nominal=Decimal("8.73"), gat_real=Decimal("4.80")),
    RateCondition(**_COMMON, term_days=182, payout_mode="source_unspecified", annual_rate=Decimal("8.20"), gat_nominal=Decimal("8.37"), gat_real=Decimal("4.45")),
    RateCondition(**_COMMON, term_days=91, payout_mode="source_unspecified", annual_rate=Decimal("7.60"), gat_nominal=Decimal("7.82"), gat_real=Decimal("3.92")),
    RateCondition(**_COMMON, term_days=28, payout_mode="source_unspecified", annual_rate=Decimal("7.00"), gat_nominal=Decimal("7.23"), gat_real=Decimal("3.35")),
    RateCondition(**_COMMON, term_days=None, payout_mode="on_demand", annual_rate=Decimal("6.90"), gat_nominal=Decimal("7.12"), gat_real=Decimal("3.25")),
)

_PERSONAL_CONDITIONS = tuple(
    replace(condition,
        product_id=PRODUCT_PERSONAL,
        product_name="Crediclub SuperTasas.com",
        customer_segment="persona_fisica",
        max_balance_per_client=Decimal("5000000"),
        commission_conditions=("La ficha no prevé comisión del producto; operaciones por corresponsales financieros "
                               "pueden generar una comisión adicional. No se cuantifica sin evidencia."),
        conditions=("Captación para persona física mayor de edad residente en México, con cuenta bancaria, "
                    "identificación oficial y comprobante de domicilio; mínimo 1 MXN y tope de 5,000,000 MXN por cliente. "
                    "Tasa fija una vez contratado; nuevas ofertas pueden cambiar."),
        source_url=SOURCE_URL_PERSONAL,
        source_page=15)
    for condition in _BUSINESS_CONDITIONS)

PUBLISHED_CONDITIONS = _PERSONAL_CONDITIONS + _BUSINESS_CONDITIONS


def published_conditions():
    """Devuelve una copia serializable del folleto público local y fechado."""
    rows=[]
    for condition in PUBLISHED_CONDITIONS:
        row=asdict(condition)
        for key,value in row.items():
            if isinstance(value,(date,Decimal)):
                row[key]=str(value)
        rows.append(row)
    return dict(source_calculated_on="2026-04-01",conditions=rows,
        note="Referencia documental local. Producto y segmento deben coincidir; no se aplica fuera de vigencia ni calcula rendimientos.")


def find_published_condition(*,product_id,customer_segment,operation_date,amount,client_total_balance,term_days,payout_mode):
    """Busca solo una coincidencia completa; devuelve None si algo no coincide."""
    if type(operation_date) is not date:
        raise ValueError("Fecha de operación explícita requerida")
    if not isinstance(amount,Decimal) or not amount.is_finite() or amount<=0:
        raise ValueError("Importe Decimal positivo requerido")
    if not isinstance(client_total_balance,Decimal) or not client_total_balance.is_finite() or client_total_balance<amount:
        raise ValueError("Saldo total del producto confirmado requerido para validar el tope por cliente")
    if term_days is not None and (type(term_days) is not int or term_days<=0):
        raise ValueError("Plazo explícito en días requerido")
    matches=[c for c in PUBLISHED_CONDITIONS if
        c.product_id==product_id and c.customer_segment==customer_segment and
        c.valid_from<=operation_date<=c.valid_to and c.term_days==term_days and c.payout_mode==payout_mode and
        c.min_amount<=amount and client_total_balance<=c.max_balance_per_client]
    return matches[0] if len(matches)==1 else None
