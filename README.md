![Cabecera](./assets/cabecera_thebridge.png)

# Proyecto ejemplo: Agente tarde cultural

Agente conversacional con `AgentState`: el LLM propone JSON, Python actualiza el estado y decide `done`. El mismo backend sirve para **CLI** y **Streamlit**.

**Requisitos:** Python 3.10+ y `GEMINI_API_KEY` en `.env`.

Dominio de la demo: planificar una tarde cultural con un agente conversacional.


---

## Estructura

Todo el código vive en la raíz del proyecto (sin carpeta `src/`). Ejecuta siempre desde aquí.

```text
.
├── app.py                 # Streamlit (UI / cliente)
├── main.py                # CLI (cliente)
├── agent.py               # procesar_turno + run_demo  ← contrato público
├── state.py               # AgentState: crear / actualizar / calcular_done
├── llm.py                 # Prompt + llamada a Gemini → JSON
├── gemini_auth.py         # Carga GEMINI_API_KEY
├── config.py              # Modelo, max_turns, guion demo
├── requirements.txt
├── .env.example
└── .streamlit/config.toml
```

---

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate          # Git Bash / macOS / Linux
# .venv\Scripts\Activate.ps1       # Windows PowerShell

pip install -r requirements.txt
cp .env.example .env               # define GEMINI_API_KEY
```

---

## Ejecución (CLI)

Antes de la web, comprueba el backend en consola:

```bash
# Guion demo de 4 turnos → imprime el estado final en JSON
python main.py

# Mismo guion con tope de turnos más bajo
python main.py --max-turns 4

# Chat por terminal (tú escribes cada mensaje)
python main.py --interactivo
```

Si la CLI falla (API key, JSON, red), la UI también fallará: arregla el backend primero.

---

## Web App Streamlit (chatbot conversacional)

### Arranque

Desde la carpeta del proyecto (con el `.venv` activo):

```bash
streamlit run app.py
```

Se abre el navegador en `http://localhost:8501` (si no, usa la URL que imprime la terminal). Deja la terminal abierta mientras usas la app.

### Qué verás en pantalla

1. **Chat** — escribe en el campo inferior (`chat_input`) y pulsa Enter.
2. **Respuesta** — el agente pregunta o cierra con un plan (2–4 ítems).
3. **Estado / traza (debug)** — expander: preferencias, plan, `done`, `error`, turnos.
4. **Sidebar**
   - **max_turns** — tope de mensajes de usuario → LLM.
   - **Nueva conversación** — reinicia chat + `AgentState`.

### Pruebas sugeridas

| Prueba | Ejemplo | Qué observar |
|--------|---------|--------------|
| Pedido vago | `Quiero una tarde cultural.` | Pregunta; `plan` vacío; `done=false` |
| Preferencias | `Cine o música, barato.` | Se rellenan intereses / presupuesto |
| Zona | `Zona centro.` | Ya hay datos mínimos; aún puede pedir confirmación |
| Cierre | `Sí, adelante, unas 3 horas.` | `plan` con ≥2 ítems; `done=true` |
| Tope | Baja `max_turns` a 2 y conversa | Aviso / bloqueo al alcanzar el límite |
| Error | API key inválida en `.env` | `error` en estado + mensaje amigable |

### Dos memorias (importante)

Streamlit guarda datos entre reruns en `st.session_state`. En esta app hay **dos** claves distintas:

| Clave | Dónde vive | Qué guarda | Para qué sirve |
|-------|------------|------------|----------------|
| `st.session_state.messages` | Frontend (UI) | Lista de burbujas `{role, content}` | Pintar el chat |
| `st.session_state.agent_state` | Backend (tarea) | Preferencias, plan, `done`, `error`, `traza` | Que el agente “recuerde” la tarea |

- **`messages`** = historial de conversación visible. Si solo tuvieras esto, el LLM no sabría de forma estructurada qué preferencias ya tienes.
- **`agent_state`** = `AgentState` del agente. Es lo que entra al prompt en cada turno y lo que actualiza `procesar_turno`.

«Nueva conversación» reinicia **las dos**. El expander de debug muestra el `agent_state`, no el hilo del chat.

### Notas

- Cada mensaje llama a **`procesar_turno(estado, mensaje)`** una vez (un turno = una llamada al LLM).
- Tema visual: `.streamlit/config.toml`.
- Para parar la app: `Ctrl+C` en la terminal.

### Si algo no carga

| Síntoma | Qué hacer |
|---------|-----------|
| Error de API key | Revisa `.env` → `GEMINI_API_KEY` |
| JSON inválido | Mira `traza` / `error` en el expander |
| Puerto ocupado | Streamlit ofrecerá otro (p. ej. 8502) o cierra la instancia anterior |


---

## Flujo completo

```text
Usuario escribe un mensaje
        │
        ▼
procesar_turno(estado, mensaje)     ← agent.py
        │
        ├─► preguntar_al_modelo()   ← llm.py   (Gemini → JSON sin "done")
        ├─► actualizar_estado()     ← state.py (preferencias, plan, respuesta)
        ├─► calcular_done()         ← state.py (Python decide done)
        └─► traza.append(...)       (ok | error)

Clientes:
  main.py  → run_demo() o --interactivo
  app.py   → chat; guarda agent_state en st.session_state
```

Parada cuando: `done=True`, hay `error`, o se alcanza `max_turns`.

---

## Qué mirar en el código

| Archivo | Rol |
|---------|-----|
| `agent.py` | Contrato único CLI + Streamlit (`procesar_turno`) |
| `state.py` | Forma del estado y guardrail de `done` |
| `llm.py` | Instrucciones al modelo (salida JSON) |
| `config.py` | `MAX_TURNS_DEFAULT`, modelo, mensajes del demo |
| `main.py` | Cliente consola |
| `app.py` | Cliente Streamlit (chat + expander debug) |
| `gemini_auth.py` | `.env` o `getpass` |
| `.streamlit/config.toml` | Colores / tipografía |

---

## Qué NO hace

- No consulta bases de datos ni RAG.
- No usa LangGraph en código.
- No HITL formal ni multi-agente.

---

## Repasar conceptos:

1. *¿Para qué sirven `max_turns` y la `traza`?*
2. *¿Quién decide `done` — el LLM o Python?*
3. *¿Qué vive en `messages` de Streamlit y qué en `agent_state`?*
