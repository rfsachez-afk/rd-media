import time
from datetime import date, timedelta

import pandas as pd
import requests
import yfinance as yf

SEC_TICKERS = "https://www.sec.gov/files/company_tickers_exchange.json"
FINNHUB = "https://finnhub.io/api/v1"


def universo_sec(user_agent: str) -> list[str]:
    r = requests.get(SEC_TICKERS, headers={"User-Agent": user_agent}, timeout=30)
    r.raise_for_status()
    j = r.json()
    cols = j["fields"]
    filas = [dict(zip(cols, x)) for x in j["data"]]
    validos = {"NYSE", "Nasdaq", "NYSE American", "NYSE Arca", "CBOE"}
    return sorted({f["ticker"].replace(".", "-") for f in filas if f.get("exchange") in validos and f.get("ticker")})


def velas_diarias(tickers: list[str], lote: int = 150, periodo: str = "18mo",
                  desde: str | None = None) -> dict[str, pd.DataFrame]:
    salida: dict[str, pd.DataFrame] = {}
    rango = {"start": desde} if desde else {"period": periodo}
    for i in range(0, len(tickers), lote):
        grupo = tickers[i:i + lote]
        df = yf.download(grupo, **rango, interval="1d", group_by="ticker", auto_adjust=True,
                         threads=True, progress=False)
        if df.empty:
            continue
        for t in grupo:
            try:
                sub = df[t] if isinstance(df.columns, pd.MultiIndex) else df
            except KeyError:
                continue
            sub = sub.dropna(how="all")
            if not sub.empty:
                salida[t] = sub
        time.sleep(1)
    return salida


def info_empresa(ticker: str) -> dict:
    t = yf.Ticker(ticker)
    try:
        info = t.info or {}
    except Exception:
        info = {}
    campos = ["longName", "sector", "industry", "longBusinessSummary", "marketCap", "trailingPE",
              "profitMargins", "revenueGrowth", "debtToEquity", "totalCash", "totalDebt",
              "recommendationKey", "numberOfAnalystOpinions", "targetMeanPrice", "shortPercentOfFloat"]
    return {k: info.get(k) for k in campos}


def proximos_resultados(ticker: str) -> date | None:
    try:
        cal = yf.Ticker(ticker).calendar
        fechas = cal.get("Earnings Date") if isinstance(cal, dict) else None
        if fechas:
            return min(f for f in fechas if f >= date.today()) if any(f >= date.today() for f in fechas) else None
    except Exception:
        return None
    return None


def noticias_finnhub(ticker: str, key: str | None, dias: int = 5) -> list[dict]:
    if not key:
        return []
    hasta = date.today()
    desde = hasta - timedelta(days=dias)
    r = requests.get(f"{FINNHUB}/company-news", params={"symbol": ticker, "from": desde.isoformat(),
                     "to": hasta.isoformat(), "token": key}, timeout=20)
    if r.status_code != 200:
        return []
    return [{"titulo": n.get("headline"), "fuente": n.get("source"), "url": n.get("url")} for n in r.json()[:5]]


def ventas_directivos_finnhub(ticker: str, key: str | None) -> dict | None:
    if not key:
        return None
    desde = (date.today() - timedelta(days=90)).isoformat()
    r = requests.get(f"{FINNHUB}/stock/insider-transactions", params={"symbol": ticker, "from": desde, "token": key}, timeout=20)
    if r.status_code != 200:
        return None
    tx = r.json().get("data", [])
    compras = sum(t.get("change", 0) for t in tx if t.get("change", 0) > 0)
    ventas = -sum(t.get("change", 0) for t in tx if t.get("change", 0) < 0)
    return {"acciones_compradas": compras, "acciones_vendidas": ventas}
