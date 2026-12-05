import numpy as np
import pandas as pd

from agente.config import cargar_config
from agente.escaner import escanear, plan_operacion
from agente.ficha import texto_ficha


def velas(tendencia: float, n: int = 300, base: float = 100, vol: int = 3_000_000, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    c = base * np.cumprod(1 + tendencia + rng.normal(0, 0.004, n))
    idx = pd.bdate_range(end="2026-12-04", periods=n)
    return pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c, "Volume": vol}, index=idx)


def test_solo_pasan_las_que_suben_y_se_ordenan():
    cfg = cargar_config()
    t = escanear({"SUBE": velas(0.002), "BAJA": velas(-0.002, seed=1), "ILIQ": velas(0.002, vol=1000, seed=2)}, cfg)
    assert list(t["ticker"]) == ["SUBE"]


def test_plan_respeta_riesgo():
    m = {"precio": 100.0, "atr": 2.0}
    p = plan_operacion(m, {"riesgo_usd": 50, "stop_atr": 1.5, "objetivo_r": 2.0})
    assert p["stop"] == 97.0 and p["objetivo"] == 106.0
    assert p["cantidad_sugerida"] == 16 and p["riesgo_usd"] <= 50


def test_ficha_se_genera_sin_datos_externos():
    cfg = cargar_config()
    fila = escanear({"SUBE": velas(0.002)}, cfg).iloc[0].to_dict()
    txt = texto_ficha("SUBE", fila, {}, plan_operacion(fila, cfg["operacion"]), None, [], None)
    assert "Operación preparada" in txt and "No es asesoría financiera" in txt
