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
- [x] Primera corrida real en la PC de Rubén (5 dic 2026, Python 3.14; arreglado emoji en consola Windows). Falta `.env` real (lo llena Rubén).
- [x] Fase 3a: backtest escrito (`python -m agente.backtest`), 6 pruebas OK
- [ ] Fase 3b: encontrar reglas con esperanza positiva. Resultado 5 dic, mercado completo 7,629 acciones, 2015-11 a 2026-12, entrada a la apertura siguiente, comisiones IBKR + 0.05% deslizamiento, máx. 10 abiertas, 60 días máx.:
  2,972 operaciones · acierto 35.0% · ganancia media $97.35 · pérdida media −$55.35 · **esperanza −0.037 R** · total **−$5,537** (−$500/año) · máxima caída −$9,324 (186 R) · peor racha 35 pérdidas.
  Referencia SPY comprar y mantener mismo período: +314% total, 13.7%/año, peor caída −34%.
  Sesgos: sin acciones deslistadas (infla resultados) y sin filtro de resultados próximos. **No operar con estas reglas.**
- [ ] Fase 4: botones Aprobar/Descartar en Telegram
- [ ] Fase 5: Interactive Brokers (cuenta de práctica), orden bracket, freno diario
- [ ] Fase 6: 1–2 meses en práctica, luego decisión

## Bróker
Interactive Brokers (acepta residentes de RD, API gratis, cuenta de práctica). Cuenta en proceso de apertura.

## Comandos
- `python -m agente.main --limite 300` prueba rápida
- `python -m agente.main --telegram` corrida completa con envío
- `python -m pytest -q` pruebas
