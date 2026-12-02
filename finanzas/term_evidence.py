"""Normaliza procedencia sin convertir condiciones observadas en cálculos."""


def document_term_observation(snapshot, *, as_of, source_document, source_page, source_line,
                              effective_from=None, effective_to=None):
    """Anota términos publicados en un documento; no afirma vigencia externa.

    Las fechas de vigencia solo se agregan cuando el contrato las publica.
    Proyecciones se etiquetan como estimaciones y los resultados/reinversiones
    no documentados permanecen desconocidos.
    """
    if not source_document or type(source_page) is not int or source_page < 1 or type(source_line) is not int or source_line < 1:
        raise ValueError("Localizador documental requerido para los términos")
    dates_contradict = effective_from is not None and effective_to is not None and effective_to < effective_from
    result = dict(snapshot)
    result.update(
        as_of=str(as_of),
        terms_source="statement_document",
        source_document=source_document,
        source_locator=f"pagina {source_page}, linea {source_line}",
        reported_date_from=str(effective_from) if effective_from is not None else None,
        reported_date_to=str(effective_to) if effective_to is not None else None,
        terms_effective_from=str(effective_from) if effective_from is not None and not dates_contradict else None,
        terms_effective_to=str(effective_to) if effective_to is not None and not dates_contradict else None,
        terms_period_status="contradictory_reported_dates" if dates_contradict else "documented_contract_period",
        rate_status="reported_observation",
        projected_yield_status="estimated" if any(
            result.get(key) is not None for key in ("projected_gross", "projected_net", "interest_at_maturity")
        ) else "not_reported",
        realized_yield=None,
        reinvested_amount=None,
        reinvestment_status="not_confirmed",
    )
    return result
