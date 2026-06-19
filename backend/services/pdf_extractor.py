"""
PDF text extraction using PyMuPDF (imported as ``fitz``).
"""
import fitz  # PyMuPDF

# The LLM has a limited context window. Job descriptions and CVs are almost
# always far below this, but we cap the extracted text defensively so a
# pathological PDF cannot blow up the prompt size (and cost).
MAX_CHARS = 100_000


def extract_text(filepath: str) -> dict:
    """
    Extract text from a PDF file, page by page.

    Returns ``{"text": str, "pages": int}``.

    Raises ``ValueError`` if the PDF contains no extractable text (e.g. a
    scanned document with no OCR layer).
    """
    chunks = []
    with fitz.open(filepath) as doc:
        page_count = doc.page_count
        for page in doc:
            chunks.append(page.get_text())

    text = "\n".join(chunks).strip()

    if not text:
        raise ValueError(
            "The PDF has no extractable text. It may be a scanned image "
            "without an OCR layer. Please provide a text-based PDF."
        )

    # Enforce the context-size cap described above.
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]

    return {"text": text, "pages": page_count}
