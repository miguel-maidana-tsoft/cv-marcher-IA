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
├── backend/        FastAPI + OpenAI + ReportLab
└── frontend/       React + Vite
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
`http://localhost:8000`. En desarrollo se define en `.env.development`.

---

## Correr en desarrollo (dos terminales)

**Terminal 1 — backend:**
```bash
cd backend
.venv\Scripts\Activate.ps1        # Windows  (o: source .venv/bin/activate)
uvicorn main:app --reload --port 8000
```

**Terminal 2 — frontend:**
```bash
cd frontend
npm run dev
```

### URLs

| Servicio | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8000 |
| Docs (Swagger) | http://localhost:8000/docs |

---

## Cómo se usa

1. Subí el **CV** del candidato (PDF).
2. Pegá o subí la **descripción del puesto** (PDF o texto).
3. Hacé clic en **Analizar compatibilidad**.
4. Mirá el **score** (0–100%) y el análisis (fortalezas / brechas / resumen).
5. Si el score es **≥ 80%**, se habilita **Descargar en formato Tsoft** (PDF).

---

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/analyze` | Analiza CV vs. JD. Devuelve score + datos estructurados. |
| `POST` | `/api/generate-tsoft` | Genera el PDF con diseño Tsoft a partir del `candidate`. |
| `GET` | `/api/health` | Liveness probe. |

Los archivos subidos se guardan en `backend/tmp/` con nombre `uuid4` y se
borran siempre (éxito y error). El PDF generado se borra automáticamente
después de enviarse al cliente.

---

## Fuera de alcance (no incluido en este MVP)

Autenticación · base de datos · cola de tareas · Docker · historial de
análisis · procesamiento batch · modo ciego (anonimización — v2).
