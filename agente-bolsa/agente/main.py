import argparse
import json
import sys
from datetime import date
from pathlib import Path

from . import datos
from .config import RAIZ, cargar_config, cargar_secretos
from .escaner import escanear, plan_operacion
from .ficha import texto_ficha
from .notificar import telegram


def correr(enviar: bool, limite_universo: int | None) -> None:
    cfg, sec = cargar_config(), cargar_secretos()
    u = cfg["universo"]
    tickers = datos.universo_sec(sec.sec_user_agent) if u["fuente"] == "sec" else u["lista"]
    if limite_universo:
        tickers = tickers[:limite_universo]
    print(f"Universo: {len(tickers)} acciones")
    velas = datos.velas_diarias(tickers, lote=u["lote"])
    tabla = escanear(velas, cfg)
    print(f"Pasan filtros: {len(tabla)}")

    fichas, dias_res = [], cfg["filtros"]["excluir_resultados_en_dias"]
    for _, fila in tabla.iterrows():
        if len(fichas) >= cfg["ranking"]["max_resultados"]:
            break
        t = fila["ticker"]
        res = datos.proximos_resultados(t)
        if res and (res - date.today()).days <= dias_res:
            continue
        m = fila.to_dict()
        plan = plan_operacion(m, cfg["operacion"])
        if plan["cantidad_sugerida"] == 0:
            continue
        info = datos.info_empresa(t)
        fichas.append({"ticker": t, "plan": plan, "texto": texto_ficha(
            t, m, info, plan, res, datos.noticias_finnhub(t, sec.finnhub_key),
            datos.ventas_directivos_finnhub(t, sec.finnhub_key))})

    salida = RAIZ / "salida"
    salida.mkdir(exist_ok=True)
    (salida / f"{date.today()}.json").write_text(json.dumps(
        [{k: v for k, v in f.items() if k != "texto"} for f in fichas], indent=2), encoding="utf-8")

    encabezado = f"🔎 Escáner {date.today():%d/%m/%Y}: {len(fichas)} oportunidades de {len(tickers)} acciones revisadas."
    if enviar:
        telegram(sec.telegram_token, sec.telegram_chat, encabezado)
        for f in fichas:
            telegram(sec.telegram_token, sec.telegram_chat, f["texto"])
    else:
        print(encabezado)
        for f in fichas:
            print("\n" + "─" * 40 + "\n" + f["texto"])


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows console defaults to cp1252
    p = argparse.ArgumentParser(description="Agente de análisis de acciones de EE. UU.")
    p.add_argument("--telegram", action="store_true", help="enviar las fichas a Telegram")
    p.add_argument("--limite", type=int, help="revisar solo las primeras N acciones (para probar)")
    a = p.parse_args()
    correr(a.telegram, a.limite)


if __name__ == "__main__":
    main()
