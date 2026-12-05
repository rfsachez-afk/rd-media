"""Backtest of the config.yaml rules over daily history.

Signal at day t close (same formulas as indicadores.resumen / escaner), entry at t+1 open,
stop = entry - stop_atr*ATR, target = entry + objetivo_r*R. Same-day stop+target counts as stop.
"""
import argparse
import pickle
import sys

import numpy as np
import pandas as pd

from . import datos
from .config import RAIZ, cargar_config, cargar_secretos
from .indicadores import atr


def indicadores_historicos(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(subset=["Open", "Close", "High", "Low", "Volume"])
    c = df["Close"]
    vol20 = df["Volume"].rolling(20).mean()
    max52 = df["High"].rolling(252, min_periods=1).max()
    a = atr(df)
    out = pd.DataFrame({
        "precio": c, "sma50": c.rolling(50).mean(), "sma200": c.rolling(200).mean(),
        "atr": a, "atr_pct": a / c * 100, "volumen_medio": vol20, "valor_negociado": vol20 * c,
        "cerca_maximo": c / max52, "fuerza_21d": c / c.shift(21) - 1, "fuerza_63d": c / c.shift(63) - 1,
    })
    out = out[np.arange(len(out)) >= 209]  # resumen() needs >= 210 bars
    return out.dropna()


def senales(velas: dict[str, pd.DataFrame], cfg: dict) -> pd.DataFrame:
    f, r = cfg["filtros"], cfg["ranking"]
    partes = []
    for t, df in velas.items():
        m = indicadores_historicos(df)
        ok = (m["precio"].between(f["precio_min"], f["precio_max"])
              & (m["volumen_medio"] >= f["volumen_medio_min"])
              & (m["valor_negociado"] >= f["valor_negociado_min"])
              & (m["atr_pct"] <= f["atr_pct_max"]))
        if f["sobre_sma50"]:
            ok &= m["precio"] > m["sma50"]
        if f["sobre_sma200"]:
            ok &= m["precio"] > m["sma200"]
        m = m[ok]
        if not m.empty:
            partes.append(m.assign(ticker=t))
    if not partes:
        return pd.DataFrame()
    s = pd.concat(partes).rename_axis("fecha").reset_index()
    g = s.groupby("fecha")
    s["puntaje"] = sum(g[k].rank(pct=True) * w for k, w in r["pesos"].items())
    return s.sort_values(["fecha", "puntaje"], ascending=[True, False])


def comision(cantidad: int, precio: float) -> float:
    """IBKR Pro fixed: $0.005/share, min $1, max 1% of trade value."""
    return min(max(cantidad * 0.005, 1.0), cantidad * precio * 0.01)


def simular(velas: dict[str, pd.DataFrame], sen: pd.DataFrame, cfg: dict,
            max_abiertas: int = 10, max_dias: int = 60, desliz: float = 0.0005) -> pd.DataFrame:
    op, top = cfg["operacion"], cfg["ranking"]["max_resultados"]
    fechas = sorted(set().union(*[df.index for df in velas.values()]))
    por_dia = {d: g.head(top) for d, g in sen.groupby("fecha")}
    abiertas, cerradas = {}, []

    for i, d in enumerate(fechas):
        # 1) manage open positions with today's bar
        for t in list(abiertas):
            p, df = abiertas[t], velas[t]
            if d not in df.index or d <= p["fecha_entrada"]:
                continue
            o, h, l, c = df.loc[d, ["Open", "High", "Low", "Close"]]
            p["dias"] += 1
            salida = motivo = None
            if o <= p["stop"]:
                salida, motivo = o, "stop (gap)"
            elif o >= p["objetivo"]:
                salida, motivo = o, "objetivo (gap)"
            elif l <= p["stop"]:
                salida, motivo = p["stop"], "stop"
            elif h >= p["objetivo"]:
                salida, motivo = p["objetivo"], "objetivo"
            elif p["dias"] >= max_dias:
                salida, motivo = c, "tiempo"
            if salida is not None:
                salida *= 1 - desliz
                q = p["cantidad"]
                neto = (salida - p["entrada"]) * q - comision(q, p["entrada"]) - comision(q, salida)
                cerradas.append({**p, "fecha_salida": d, "salida": salida, "motivo": motivo,
                                 "pnl_usd": neto, "r": neto / op["riesgo_usd"]})
                del abiertas[t]

        # 2) yesterday's signals enter at today's open
        if i == 0 or fechas[i - 1] not in por_dia:
            continue
        for _, s in por_dia[fechas[i - 1]].iterrows():
            t = s["ticker"]
            if len(abiertas) >= max_abiertas or t in abiertas or d not in velas[t].index:
                continue
            entrada = float(velas[t].loc[d, "Open"]) * (1 + desliz)
            riesgo = op["stop_atr"] * s["atr"]
            q = int(op["riesgo_usd"] // riesgo) if riesgo > 0 else 0
            if q == 0 or not np.isfinite(entrada):
                continue
            abiertas[t] = {"ticker": t, "fecha_entrada": d, "entrada": entrada, "cantidad": q,
                           "stop": entrada - riesgo, "objetivo": entrada + op["objetivo_r"] * riesgo, "dias": 0}
    return pd.DataFrame(cerradas)


def informe(tr: pd.DataFrame, riesgo_usd: float) -> dict:
    if tr.empty:
        return {"operaciones": 0}
    tr = tr.sort_values("fecha_salida")
    gan, per = tr[tr.pnl_usd > 0], tr[tr.pnl_usd <= 0]
    curva = tr.pnl_usd.cumsum()
    caida = float((curva - curva.cummax().clip(lower=0)).min())
    anos = (tr.fecha_salida.max() - tr.fecha_entrada.min()).days / 365.25
    capital = tr.entrada * tr.cantidad
    return {
        "periodo": f"{tr.fecha_entrada.min():%Y-%m-%d} a {tr.fecha_salida.max():%Y-%m-%d}",
        "operaciones": len(tr),
        "acierto_pct": round(len(gan) / len(tr) * 100, 1),
        "ganancia_media_usd": round(gan.pnl_usd.mean(), 2) if len(gan) else 0,
        "perdida_media_usd": round(per.pnl_usd.mean(), 2) if len(per) else 0,
        "esperanza_r": round(tr.r.mean(), 3),
        "resultado_total_usd": round(tr.pnl_usd.sum(), 2),
        "resultado_por_ano_usd": round(tr.pnl_usd.sum() / anos, 2) if anos > 0 else None,
        "maxima_caida_usd": round(caida, 2),
        "maxima_caida_en_r": round(caida / riesgo_usd, 1),
        "peor_racha_perdedora": int((tr.pnl_usd <= 0).astype(int).groupby((tr.pnl_usd > 0).cumsum()).sum().max()),
        "comisiones_incluidas": True,
        "capital_medio_por_operacion_usd": round(capital.mean(), 0),
        "dias_medios_abierta": round(tr.dias.mean(), 1),
        "salidas": tr.motivo.value_counts().to_dict(),
        "por_ano_usd": tr.groupby(tr.fecha_salida.dt.year).pnl_usd.sum().round(0).to_dict(),
    }


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Backtest de las reglas de config.yaml")
    p.add_argument("--limite", type=int, help="usar solo las primeras N acciones del universo")
    p.add_argument("--desde", default="2015-01-01")
    p.add_argument("--max-abiertas", type=int, default=10)
    p.add_argument("--max-dias", type=int, default=60)
    a = p.parse_args()

    cfg = cargar_config()
    u = cfg["universo"]
    tickers = datos.universo_sec(cargar_secretos().sec_user_agent) if u["fuente"] == "sec" else u["lista"]
    if a.limite:
        tickers = tickers[:a.limite]
    # Local cache written only by this script (.cache/ is gitignored); never load external pickles.
    cache = RAIZ / ".cache" / f"bt_{len(tickers)}_{a.desde}.pkl"
    if cache.exists():
        velas = pickle.loads(cache.read_bytes())
    else:
        velas = datos.velas_diarias(tickers, lote=u["lote"], desde=a.desde)
        cache.parent.mkdir(exist_ok=True)
        cache.write_bytes(pickle.dumps(velas))
    print(f"Universo: {len(tickers)} acciones, con datos: {len(velas)}")

    tr = simular(velas, senales(velas, cfg), cfg, a.max_abiertas, a.max_dias)
    salida = RAIZ / "salida"
    salida.mkdir(exist_ok=True)
    tr.to_csv(salida / "backtest_operaciones.csv", index=False)
    for k, v in informe(tr, cfg["operacion"]["riesgo_usd"]).items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
