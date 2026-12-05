from dataclasses import dataclass
from pathlib import Path
import os

import yaml
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Secretos:
    sec_user_agent: str
    finnhub_key: str | None
    telegram_token: str | None
    telegram_chat: str | None


def cargar_config(ruta: Path = RAIZ / "config.yaml") -> dict:
    with open(ruta, encoding="utf-8") as f:
        return yaml.safe_load(f)


def cargar_secretos() -> Secretos:
    load_dotenv(RAIZ / ".env")
    agente = os.getenv("SEC_USER_AGENT", "").strip()
    if not agente:
        raise SystemExit("Falta SEC_USER_AGENT en .env (la SEC exige nombre y correo).")
    return Secretos(
        sec_user_agent=agente,
        finnhub_key=os.getenv("FINNHUB_API_KEY") or None,
        telegram_token=os.getenv("TELEGRAM_BOT_TOKEN") or None,
        telegram_chat=os.getenv("TELEGRAM_CHAT_ID") or None,
    )
