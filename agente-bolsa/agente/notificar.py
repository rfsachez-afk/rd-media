import requests

LIMITE = 4000


def telegram(token: str | None, chat: str | None, texto: str) -> bool:
    if not token or not chat:
        print(texto)
        return False
    ok = True
    for i in range(0, len(texto), LIMITE):
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                          json={"chat_id": chat, "text": texto[i:i + LIMITE], "disable_web_page_preview": True}, timeout=20)
        ok &= r.status_code == 200
    return ok
