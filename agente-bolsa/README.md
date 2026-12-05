# Agente de bolsa — v1 (escáner + fichas)

Revisa todas las acciones de EE. UU. listadas en la SEC, filtra con las reglas de `config.yaml`, las ordena y prepara una ficha por acción con operación propuesta (entrada, stop, objetivo, cantidad). No envía órdenes: eso llega en la fase de IBKR, siempre con tu aprobación.

## Instalar (Windows)

```powershell
cd agente-bolsa
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
notepad .env
```

En `.env` pon como mínimo `SEC_USER_AGENT` (tu nombre y correo; la SEC lo exige). `FINNHUB_API_KEY` (gratis en finnhub.io) agrega noticias y compras/ventas de directivos. `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` para recibirlo en el celular (bot creado con @BotFather).

## Usar

```powershell
python -m agente.main --limite 300      # prueba rápida con 300 acciones
python -m agente.main                   # mercado completo (~20–40 min)
python -m agente.main --telegram        # además envía las fichas a Telegram
python -m pytest -q                     # pruebas
```

Para que corra solo cada noche: Programador de tareas de Windows → acción `.venv\Scripts\python.exe -m agente.main --telegram`, iniciar en la carpeta del proyecto, lunes a viernes 9:00 p. m.

## Reglas

Todo se ajusta en `config.yaml`: precio, liquidez mínima, tendencia (sobre medias de 50 y 200 días), volatilidad máxima, exclusión por resultados próximos, pesos del ranking y riesgo por operación en USD.

## Fases siguientes

1. Backtest de estas reglas con años de historia.
2. Botones Aprobar/Descartar en Telegram.
3. Conexión a Interactive Brokers (cuenta de práctica primero) con orden + stop + objetivo y freno de pérdida diaria.

Análisis automático con reglas fijas. No es asesoría financiera.
