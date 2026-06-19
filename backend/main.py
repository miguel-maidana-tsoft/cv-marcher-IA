"""
DocAI — CV Matcher backend (FastAPI).

Endpoints:
  POST /api/analyze         — analyze a CV against a job description.
  POST /api/generate-tsoft  — render the candidate as a Tsoft-branded PDF.
  GET  /api/health          — liveness probe.
"""
import os
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from starlette.background import BackgroundTask

from config import settings
from services import openai_service, pdf_extractor, tsoft_generator

# Fail fast on missing critical configuration (OPENAI_API_KEY / OPENAI_MODEL).
settings.validate()

TMP_DIR = os.path.join(os.path.dirname(__file__), "tmp")
os.makedirs(TMP_DIR, exist_ok=True)

app = FastAPI(title="DocAI — CV Matcher", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _safe_remove(path: str) -> None:
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


async def _save_upload(upload: UploadFile, dest: str) -> None:
    """Stream an upload to disk, enforcing the max file size."""
    size = 0
    with open(dest, "wb") as out:
        while True:
            chunk = await upload.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > settings.MAX_FILE_SIZE:
                out.close()
                _safe_remove(dest)
                raise HTTPException(
                    status_code=413,
                    detail="El archivo supera el tamaño máximo de 10MB.",
                )
            out.write(chunk)


def _is_pdf(upload: UploadFile) -> bool:
    name = (upload.filename or "").lower()
    return name.endswith(".pdf") or upload.content_type == "application/pdf"


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze(
    cv_file: UploadFile = File(...),
    jd_file: UploadFile | None = File(None),
    jd_text: str | None = Form(None),
):
    # --- Validation --------------------------------------------------------
    if not _is_pdf(cv_file):
        raise HTTPException(status_code=400, detail="El CV debe ser un PDF.")

    has_jd_file = jd_file is not None and (jd_file.filename or "").strip() != ""
    has_jd_text = jd_text is not None and jd_text.strip() != ""

    if not has_jd_file and not has_jd_text:
        raise HTTPException(
            status_code=400,
            detail="Debe proporcionar la descripción del puesto como PDF o texto.",
        )
    if has_jd_file and not _is_pdf(jd_file):
        raise HTTPException(
            status_code=400, detail="El job description debe ser un PDF."
        )

    request_id = uuid4().hex
    cv_path = os.path.join(TMP_DIR, f"{request_id}_cv.pdf")
    jd_path = os.path.join(TMP_DIR, f"{request_id}_jd.pdf")

    try:
        # --- Persist and extract ------------------------------------------
        await _save_upload(cv_file, cv_path)

        if has_jd_file:
            await _save_upload(jd_file, jd_path)
            try:
                jd_extracted = pdf_extractor.extract_text(jd_path)["text"]
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc))
        else:
            jd_extracted = jd_text.strip()

        try:
            cv_extracted = pdf_extractor.extract_text(cv_path)["text"]
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

        # --- Analyze ------------------------------------------------------
        try:
            result = openai_service.analyze_match(cv_extracted, jd_extracted)
        except Exception as exc:  # noqa: BLE001 - surface as 500 to client
            raise HTTPException(
                status_code=500,
                detail=f"Error al analizar el match con la IA: {exc}",
            )

        score = int(result.get("score", 0))
        return JSONResponse(
            {
                "status": "ok",
                "score": score,
                "eligible": score >= settings.MATCH_THRESHOLD,
                "candidate": result.get("candidate", {}),
                "match_analysis": result.get("match_analysis", {}),
            }
        )
    finally:
        # Always clean up uploaded files, on success and error alike.
        _safe_remove(cv_path)
        _safe_remove(jd_path)


class CandidatePayload(BaseModel):
    # Accept the full `candidate` object verbatim. We keep the model open so
    # the structure returned by /api/analyze flows through unchanged.
    model_config = {"extra": "allow"}

    name: str | None = None
    title: str | None = None
    profile_summary: str | None = None
    technical_skills: dict | None = None
    experience: list | None = None
    education: list | None = None


@app.post("/api/generate-tsoft")
async def generate_tsoft(candidate: CandidatePayload):
    candidate_data = candidate.model_dump()

    raw_name = (candidate_data.get("name") or "candidate").strip()
    # Sanitize for use in a download filename.
    safe_name = "".join(
        ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in raw_name
    ) or "candidate"

    pdf_path = os.path.join(TMP_DIR, f"{uuid4().hex}_tsoft.pdf")
    try:
        tsoft_generator.generate(candidate_data, pdf_path)
    except Exception as exc:  # noqa: BLE001
        _safe_remove(pdf_path)
        raise HTTPException(
            status_code=500, detail=f"Error al generar el PDF Tsoft: {exc}"
        )

    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=f"{safe_name}_tsoft.pdf",
        background=BackgroundTask(_safe_remove, pdf_path),
    )
