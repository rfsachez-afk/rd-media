import numpy as np
import pandas as pd


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    prev = df["Close"].shift(1)
    rango = pd.concat([df["High"] - df["Low"], (df["High"] - prev).abs(), (df["Low"] - prev).abs()], axis=1).max(axis=1)
    return rango.rolling(n).mean()


def resumen(df: pd.DataFrame) -> dict | None:
    """Métricas de una acción a partir de velas diarias (mínimo ~1 año)."""
    df = df.dropna(subset=["Close", "High", "Low", "Volume"])
    if len(df) < 210:
        return None
    c = df["Close"]
    ultimo = float(c.iloc[-1])
    a = float(atr(df).iloc[-1])
    vol20 = float(df["Volume"].tail(20).mean())
    max52 = float(df["High"].tail(252).max())
    min52 = float(df["Low"].tail(252).min())
    ret = lambda n: float(c.iloc[-1] / c.iloc[-1 - n] - 1)
    diarios = c.pct_change().dropna().tail(252)
    return {
        "precio": ultimo,
        "sma50": float(c.tail(50).mean()),
        "sma200": float(c.tail(200).mean()),
        "atr": a,
        "atr_pct": a / ultimo * 100,
        "volumen_medio": vol20,
        "valor_negociado": vol20 * ultimo,
        "max_52s": max52,
        "min_52s": min52,
        "cerca_maximo": ultimo / max52,
        "fuerza_21d": ret(21),
        "fuerza_63d": ret(63),
        "volatilidad_anual": float(diarios.std() * np.sqrt(252)),
        "peor_dia_1a": float(diarios.min()),
        "dias_sube_pct": float((diarios > 0).mean()),
    }
