# DocAI · CV Matcher Tsoft

MVP web app que evalúa el match entre el CV de un candidato y una descripción
de puesto usando la API de OpenAI, y exporta el CV al formato visual de Tsoft.

---

## Requisitos

- **Python 3.11+** (probado con 3.14)
- **Node 18+** (probado con Node 22)
- Una **API key de OpenAI** con acceso al modelo `gpt-5-nano`

---

## Estructura

```
.
├── backend/                      FastAPI + OpenAI + ReportLab
│   ├── services/
│   │   ├── openai_service.py     Análisis CV vs. JD (rúbrica + seed)
│   │   ├── pdf_extractor.py      Extracción de texto de PDFs
│   │   ├── tsoft_generator.py    Genera el PDF con diseño Tsoft
│   │   └── storage.py            Persistencia local (PDFs + historial)
│   ├── generated/                PDFs generados (efímeros, NO se versiona)
│   ├── tmp/                      Uploads temporales (NO se versiona)
│   └── history.json              Historial de análisis (NO se versiona)
└── frontend/                     React + Vite
    └── TSOFT_Design_System_v1.md Guía de diseño corporativa aplicada
```

---

## Setup — Backend

```bash
cd backend

# 1. Crear y activar el entorno virtual
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar variables de entorno
copy .env.example .env      # Windows
# cp .env.example .env       # macOS / Linux
# Editar .env y completar OPENAI_API_KEY
```

Variables en `.env`:

| Variable | Descripción |
|---|---|
| `OPENAI_API_KEY` | API key de OpenAI (obligatoria) |
| `OPENAI_MODEL` | Modelo a usar — debe ser `gpt-5-nano` |
| `MATCH_THRESHOLD` | Umbral de elegibilidad (default `80`) |
| `ALLOWED_ORIGINS` | Orígenes CORS permitidos, separados por coma |

> El backend valida `OPENAI_API_KEY` y `OPENAI_MODEL` al arrancar: si faltan,
> falla inmediatamente con un error descriptivo.

---

## Setup — Frontend

```bash
cd frontend
npm install
```

La URL del backend se toma de `import.meta.env.VITE_API_URL`, con fallback a
`http://localhost:8080`. En desarrollo se define en `.env.development`.

---

## Correr en desarrollo (dos terminales)

> **Nota sobre el puerto:** el backend corre en **8080**, no en 8000. En Windows
> el 8000 suele estar reservado por el sistema (rango excluido), lo que provoca
> un `WinError 10013`. Si en tu máquina el 8000 está libre, podés usarlo
> ajustando también `VITE_API_URL` en `frontend/.env.development`.

**Terminal 1 — backend:**
```bash
cd backend
.venv\Scripts\Activate.ps1        # Windows  (o: source .venv/bin/activate)
uvicorn main:app --port 8080
```

> Se corre **sin `--reload`** a propósito: si el proyecto vive dentro de OneDrive,
> el watcher detecta cambios constantes en `.venv` y reinicia en loop. Sin
> `--reload` no se reinicia solo; si editás código Python, frená (Ctrl+C) y volvé
> a levantarlo.

**Terminal 2 — frontend:**
```bash
cd frontend
npm run dev
```

### URLs

| Servicio | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8080 |
| Docs (Swagger) | http://localhost:8080/docs |

---

## Cómo se usa

1. Subí el **CV** del candidato (PDF).
2. Pegá o subí la **descripción del puesto** (PDF o texto).
3. Hacé clic en **Analizar compatibilidad**.
4. Pasás a la pantalla de **informe**: score (0–100%), veredicto y análisis
   (fortalezas / brechas / resumen), todo en español.
5. Si el score es **≥ 80%**, se habilita **Descargar en formato Tsoft** (PDF).
   Si queda **entre 70 y 79%**, aparece un botón secundario *"Descargar de
   todos modos"* para casos límite.

El score se calcula **siempre contra la descripción del puesto**: mide cuánto
cumple el candidato de lo que el puesto exige (no es una nota absoluta del CV).

---

## Comportamiento de la IA (scoring)

- El análisis usa una **rúbrica ponderada explícita** (skills 40% · experiencia
  30% · dominio 15% · educación 10% · idioma/soft 5%) para que el puntaje sea lo
  más consistente posible.
- Se envía un **`seed` fijo** para reproducibilidad *best-effort*.
- **Limitación conocida:** `gpt-5-nano` obliga `temperature=1` (no se puede
  bajar), así que persiste algo de variación entre corridas (±1–2 puntos
  típicos). Para determinismo total habría que cambiar a un modelo que permita
  `temperature=0` (ej. `gpt-4o-mini`) o promediar N corridas.

---

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/analyze` | Analiza CV vs. JD. Devuelve score + datos estructurados. |
| `POST` | `/api/generate-tsoft` | Genera el PDF con diseño Tsoft a partir del `candidate`. |
| `GET` | `/api/history` | Historial local de análisis (últimos 30 días, más nuevo primero). |
| `GET` | `/api/health` | Liveness probe. |

---

## Persistencia local

Pensada para uso interno en una sola máquina (no hay base de datos ni nube).

| Qué | Dónde | Retención |
|---|---|---|
| Uploads (CV + JD) | `backend/tmp/` | Se borran **siempre**, al terminar cada análisis (éxito o error). |
| PDFs generados | `backend/generated/` | Auto-borrado a los **30 min**. |
| Historial de análisis | `backend/history.json` | **30 días** (metadata: fecha, candidato, título, score, elegible — **sin** contenido del CV). |

Un **janitor** en segundo plano (arranca con el server) barre cada 5 minutos y
elimina lo vencido, aunque no haya nuevos requests. Los parámetros de retención
son constantes en `backend/services/storage.py` (`PDF_TTL_MINUTES`,
`HISTORY_TTL_DAYS`).

> `backend/generated/`, `backend/history.json` y `backend/.env` están en
> `.gitignore` — contienen datos sensibles y nunca se versionan.

---

## Diseño

La UI sigue el **TSOFT Design System v1.0** (ver
`frontend/TSOFT_Design_System_v1.md`): navy `#0D1B3E` predominante, rojo
`#C8102E` solo como acento, tipografía Calibri, cards limpias y foco en
accesibilidad (WCAG AA: navegación por teclado, labels, focus visible).

---

## Fuera de alcance (no incluido en este MVP)

Autenticación · base de datos · cola de tareas · Docker · procesamiento batch ·
storage en la nube · modo ciego (anonimización — v2).
