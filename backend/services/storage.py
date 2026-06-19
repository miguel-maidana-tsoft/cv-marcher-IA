"""
Local persistence for generated PDFs and analysis history.

* Generated Tsoft PDFs are written to ``backend/generated/`` and auto-removed
  after ``PDF_TTL_MINUTES``.
* Analysis records are appended to ``backend/history.json`` and kept for
  ``HISTORY_TTL_DAYS``.

A periodic janitor (started from ``main``) enforces both retention windows, so
files disappear on time even when no new requests arrive.
"""
import json
import os
import threading
import time
import uuid
from datetime import datetime, timezone

_BASE = os.path.dirname(os.path.dirname(__file__))  # backend/
GENERATED_DIR = os.path.join(_BASE, "generated")
HISTORY_PATH = os.path.join(_BASE, "history.json")

# Retention windows.
PDF_TTL_MINUTES = 30
HISTORY_TTL_DAYS = 30
MAX_HISTORY_ENTRIES = 5000  # safety cap

_history_lock = threading.Lock()

os.makedirs(GENERATED_DIR, exist_ok=True)

# Values the model sometimes returns when a field is missing in the CV.
_PLACEHOLDERS = {
    "", "no especificado", "no especificada", "sin nombre", "n/a", "na",
    "not specified", "unknown", "desconocido", "-", "—", "candidate",
}


def clean_name(value) -> str:
    """Return a trimmed name, or '' for empty/placeholder values."""
    text = str(value or "").strip()
    return "" if text.lower() in _PLACEHOLDERS else text


def safe_filename(name: str) -> str:
    """Sanitize a name for use inside a filename."""
    return "".join(
        ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in name
    ).strip("_")


# ---------------------------------------------------------------------------
# Generated PDFs
# ---------------------------------------------------------------------------
def new_pdf_path(candidate_name: str) -> tuple[str, str]:
    """
    Build a (disk_path, download_name) pair for a new generated PDF.

    The on-disk name is timestamped so files sort chronologically and never
    collide; the download name is the clean, user-facing one.
    """
    clean = clean_name(candidate_name)
    safe = safe_filename(clean)
    download_name = f"CV_Tsoft_{safe}.pdf" if safe else "CV_Tsoft.pdf"
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    disk_name = f"{stamp}_{safe or 'CV'}_{uuid.uuid4().hex[:6]}.pdf"
    return os.path.join(GENERATED_DIR, disk_name), download_name


def cleanup_generated(ttl_minutes: int = PDF_TTL_MINUTES) -> int:
    """Delete generated PDFs older than ``ttl_minutes``. Returns count removed."""
    cutoff = time.time() - ttl_minutes * 60
    removed = 0
    try:
        for name in os.listdir(GENERATED_DIR):
            path = os.path.join(GENERATED_DIR, name)
            try:
                if os.path.isfile(path) and os.path.getmtime(path) < cutoff:
                    os.remove(path)
                    removed += 1
            except OSError:
                pass
    except OSError:
        pass
    return removed


# ---------------------------------------------------------------------------
# Analysis history
# ---------------------------------------------------------------------------
def _load() -> list:
    try:
        with open(HISTORY_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def _save(entries: list) -> None:
    tmp = HISTORY_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(entries, fh, ensure_ascii=False, indent=2)
    os.replace(tmp, HISTORY_PATH)


def _prune(entries: list, ttl_days: int = HISTORY_TTL_DAYS) -> list:
    cutoff = datetime.now(timezone.utc).timestamp() - ttl_days * 86400
    kept = [
        e for e in entries
        if isinstance(e.get("ts"), (int, float)) and e["ts"] >= cutoff
    ]
    return kept[-MAX_HISTORY_ENTRIES:]


def add_history(score: int, eligible: bool, candidate: dict) -> None:
    """Append one analysis record (metadata only — no CV contents)."""
    now = datetime.now(timezone.utc)
    entry = {
        "id": uuid.uuid4().hex,
        "ts": now.timestamp(),
        "date": now.astimezone().isoformat(timespec="seconds"),
        "candidate_name": clean_name((candidate or {}).get("name")),
        "candidate_title": str((candidate or {}).get("title") or "").strip(),
        "score": score,
        "eligible": eligible,
    }
    with _history_lock:
        entries = _prune(_load())
        entries.append(entry)
        _save(entries)


def get_history() -> list:
    """Return history entries, newest first, within the retention window."""
    with _history_lock:
        return list(reversed(_prune(_load())))


def cleanup_history(ttl_days: int = HISTORY_TTL_DAYS) -> None:
    with _history_lock:
        _save(_prune(_load(), ttl_days))
