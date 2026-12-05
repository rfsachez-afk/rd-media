# Para Claude Code (terminal): continúa este proyecto

1. Lee `CLAUDE.md` (contexto, reglas no negociables y estado) y `README.md`.
2. Trabaja dentro de esta carpeta `agente-bolsa/`. No toques nada fuera de ella (el resto del repo es de videos).
3. Prepara el entorno: `py -3.12 -m venv .venv`, actívalo, `pip install -r requirements.txt`.
4. Si no existe `.env`, cópialo desde `.env.example` y pídele a Rubén que lo llene él a mano (nunca pidas que pegue claves en el chat).
5. Corre `python -m pytest -q` y luego `python -m agente.main --limite 300`. Corrige lo que falle con datos reales.
6. Siguiente tarea: Fase 3, backtest de las reglas de `config.yaml` con varios años de historia (acierto, ganancia media vs pérdida media, máxima caída, comisiones incluidas). Reporta los números sin maquillar.
7. Al terminar cada paso, actualiza la sección "Estado" de `CLAUDE.md` y haz commit + push para que la sesión de Claude en el chat lo vea.
