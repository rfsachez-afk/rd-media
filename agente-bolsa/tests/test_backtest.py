import pandas as pd

from agente.backtest import comision, informe, simular


def _velas(filas):
    idx = pd.bdate_range("2024-01-01", periods=len(filas))
    return pd.DataFrame(filas, columns=["Open", "High", "Low", "Close"], index=idx).assign(Volume=1e6)


CFG = {"operacion": {"riesgo_usd": 50, "stop_atr": 1.5, "objetivo_r": 2.0}, "ranking": {"max_resultados": 10}}


def _senal(fecha, atr=2.0):
    return pd.DataFrame([{"fecha": fecha, "ticker": "X", "atr": atr, "puntaje": 1.0}])


def test_objetivo_y_stop_con_comisiones():
    sube = _velas([(100, 100, 100, 100), (100, 101, 99, 100), (101, 107, 100, 106)])
    tr = simular({"X": sube}, _senal(sube.index[0]), CFG, desliz=0)
    t = tr.iloc[0]
    assert t.motivo == "objetivo" and t.cantidad == 16 and t.salida == 106
    assert round(t.pnl_usd, 2) == 16 * 6 - 2  # two $1 minimum commissions

    baja = _velas([(100, 100, 100, 100), (100, 101, 99, 100), (99, 99, 96, 97)])
    t = simular({"X": baja}, _senal(baja.index[0]), CFG, desliz=0).iloc[0]
    assert t.motivo == "stop" and t.salida == 97


def test_mismo_dia_cuenta_como_stop_y_gap_sale_a_la_apertura():
    ambos = _velas([(100, 100, 100, 100), (100, 100, 100, 100), (100, 110, 90, 100)])
    assert simular({"X": ambos}, _senal(ambos.index[0]), CFG, desliz=0).iloc[0].motivo == "stop"
    gap = _velas([(100, 100, 100, 100), (100, 100, 100, 100), (90, 91, 89, 90)])
    t = simular({"X": gap}, _senal(gap.index[0]), CFG, desliz=0).iloc[0]
    assert t.motivo == "stop (gap)" and t.salida == 90


def test_comision_e_informe():
    assert comision(16, 100) == 1.0 and comision(1000, 50) == 5.0
    sube = _velas([(100, 100, 100, 100), (100, 101, 99, 100), (101, 107, 100, 106)])
    r = informe(simular({"X": sube}, _senal(sube.index[0]), CFG, desliz=0), 50)
    assert r["operaciones"] == 1 and r["acierto_pct"] == 100.0
