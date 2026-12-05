from datetime import date


def _pct(x):
    return "s/d" if x is None else f"{x * 100:.1f}%"


def _usd(x):
    if x is None:
        return "s/d"
    for u, d in (("B", 1e9), ("M", 1e6)):
        if abs(x) >= d:
            return f"${x / d:,.1f} {u}"
    return f"${x:,.2f}"


def alertas(m: dict, info: dict, resultados: date | None, directivos: dict | None) -> list[str]:
    a = []
    if resultados and (resultados - date.today()).days <= 10:
        a.append(f"Presenta resultados el {resultados:%d/%m}: ese día el precio puede saltar mucho en cualquier dirección.")
    if (info.get("debtToEquity") or 0) > 200:
        a.append("Tiene mucha deuda comparada con su patrimonio.")
    if (info.get("profitMargins") or 0) < 0:
        a.append("La empresa está perdiendo dinero (margen negativo).")
    if (info.get("shortPercentOfFloat") or 0) > 0.15:
        a.append("Muchos inversionistas apuestan a que baja (alto interés en corto).")
    if m["atr_pct"] > 4:
        a.append(f"Es volátil: se mueve en promedio {m['atr_pct']:.1f}% por día.")
    if directivos and directivos["acciones_vendidas"] > 3 * max(directivos["acciones_compradas"], 1):
        a.append("Los directivos han vendido bastantes acciones en los últimos 3 meses.")
    return a


def texto_ficha(t: str, m: dict, info: dict, plan: dict, resultados: date | None,
                noticias: list[dict], directivos: dict | None) -> str:
    nombre = info.get("longName") or t
    resumen_neg = (info.get("longBusinessSummary") or "").split(". ")[0]
    lineas = [
        f"📊 {nombre} ({t})",
        f"{info.get('sector') or ''} · {info.get('industry') or ''}".strip(" ·"),
        "",
        f"Qué hace: {resumen_neg}." if resumen_neg else "Qué hace: s/d",
        "",
        "Salud de la empresa",
        f"• Tamaño: {_usd(info.get('marketCap'))} · Margen: {_pct(info.get('profitMargins'))} · Crecimiento ventas: {_pct(info.get('revenueGrowth'))}",
        f"• Analistas: {info.get('recommendationKey') or 's/d'} ({info.get('numberOfAnalystOpinions') or 0}) · Precio objetivo medio: {_usd(info.get('targetMeanPrice'))}",
        "",
        "Cómo se mueve",
        f"• Precio: ${m['precio']:,.2f} · Rango 1 año: ${m['min_52s']:,.2f} – ${m['max_52s']:,.2f}",
        f"• 1 mes: {_pct(m['fuerza_21d'])} · 3 meses: {_pct(m['fuerza_63d'])} · Peor día del año: {_pct(m['peor_dia_1a'])}",
        "",
        "Operación preparada (pendiente de tu aprobación)",
        f"• Entrada ~${plan['entrada']:,.2f} · Stop ${plan['stop']:,.2f} · Objetivo ${plan['objetivo']:,.2f}",
        f"• Cantidad sugerida: {plan['cantidad_sugerida']} acciones (${plan['capital_usd']:,.0f}); si toca el stop pierdes ~${plan['riesgo_usd']:,.0f}",
        "",
        "Escenarios",
        f"• Si cierra por encima de ${m['max_52s']:,.2f}: rompe su máximo del año, la tendencia sigue.",
        f"• Si pierde ${plan['stop']:,.2f}: la idea queda invalidada, se sale.",
    ]
    al = alertas(m, info, resultados, directivos)
    if al:
        lineas += ["", "⚠️ Lo que debes saber"] + [f"• {x}" for x in al]
    if noticias:
        lineas += ["", "Noticias recientes"] + [f"• {n['titulo']} ({n['fuente']})" for n in noticias[:3]]
    lineas += ["", "Análisis automático con reglas fijas. No es asesoría financiera; la decisión es tuya."]
    return "\n".join(lineas)
