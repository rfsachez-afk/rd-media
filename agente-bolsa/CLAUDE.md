# Agente de bolsa — contexto del proyecto

Dueño: Rubén Sánchez (La Romana, RD). Idioma de trabajo: español.

## Objetivo
Agente que analiza el mercado de acciones de EE. UU., prepara operaciones (entrada, stop, objetivo, cantidad) con una ficha en lenguaje simple y las envía a Telegram para que Rubén las apruebe. Rubén solo fija cantidad/riesgo y aprueba; el agente hace el resto.

## Reglas no negociables
- Ninguna orden se envía sin aprobación explícita de Rubén en Telegram.
- Claves (IBKR, Telegram, Finnhub) solo en `.env` local; nunca en el repo ni en chats.
- Freno de pérdida diaria obligatorio antes de operar con dinero real.
- Orden de fases: backtest y cuenta de práctica antes de cuenta real.
- Nada de promesas de acierto: todo resultado se mide en el diario y el backtest.

## Estado
- [x] Fase 1–2: datos (Yahoo, SEC, Finnhub), escáner, fichas, envío a Telegram — `agente/`
- [ ] Primera corrida real en la PC de Rubén (`python -m agente.main --limite 300`)
- [ ] Fase 3: backtest de las reglas de `config.yaml`
- [ ] Fase 4: botones Aprobar/Descartar en Telegram
- [ ] Fase 5: Interactive Brokers (cuenta de práctica), orden bracket, freno diario
- [ ] Fase 6: 1–2 meses en práctica, luego decisión

## Bróker
Interactive Brokers (acepta residentes de RD, API gratis, cuenta de práctica). Cuenta en proceso de apertura.

## Comandos
- `python -m agente.main --limite 300` prueba rápida
- `python -m agente.main --telegram` corrida completa con envío
- `python -m pytest -q` pruebas
