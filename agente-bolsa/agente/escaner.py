import pandas as pd

from .indicadores import resumen


def pasa_filtros(m: dict, f: dict) -> bool:
    return (
        f["precio_min"] <= m["precio"] <= f["precio_max"]
        and m["volumen_medio"] >= f["volumen_medio_min"]
        and m["valor_negociado"] >= f["valor_negociado_min"]
        and (not f["sobre_sma50"] or m["precio"] > m["sma50"])
        and (not f["sobre_sma200"] or m["precio"] > m["sma200"])
        and m["atr_pct"] <= f["atr_pct_max"]
    )


def escanear(velas: dict[str, pd.DataFrame], cfg: dict) -> pd.DataFrame:
    filas = []
    for t, df in velas.items():
        m = resumen(df)
        if m and pasa_filtros(m, cfg["filtros"]):
            filas.append({"ticker": t, **m})
    if not filas:
        return pd.DataFrame()
    tabla = pd.DataFrame(filas)
    pesos = cfg["ranking"]["pesos"]
    tabla["puntaje"] = sum(tabla[k].rank(pct=True) * w for k, w in pesos.items())
    return tabla.sort_values("puntaje", ascending=False).reset_index(drop=True)


def plan_operacion(m: dict, op: dict) -> dict:
    entrada = m["precio"]
    stop = entrada - op["stop_atr"] * m["atr"]
    riesgo_accion = entrada - stop
    objetivo = entrada + op["objetivo_r"] * riesgo_accion
    cantidad = int(op["riesgo_usd"] // riesgo_accion) if riesgo_accion > 0 else 0
    return {"entrada": entrada, "stop": stop, "objetivo": objetivo, "cantidad_sugerida": cantidad,
            "riesgo_usd": cantidad * riesgo_accion, "capital_usd": cantidad * entrada}
