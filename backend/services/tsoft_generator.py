"""
Tsoft-branded CV PDF generator.

Renders a two-column resume:
  * Left column  — dark background, candidate identity + profile + skills.
  * Right column — light background, work experience + education.

Built with ReportLab's low-level canvas so we have full control over the
multi-column layout, background fills and the brand accent colour.

The renderer supports automatic page breaks: when content overflows the
current page a new page is started with the same column backgrounds.
"""
from uuid import uuid4

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

# --- Brand palette (TSOFT Design System v1.0) ------------------------------
DARK = HexColor("#0D1B3E")      # Navy Primary — left column background
RED = HexColor("#C8102E")       # Tsoft Red — accent
WHITE = HexColor("#FFFFFF")
LIGHT_GREY = HexColor("#AEB6C7")  # subtitle text on navy column
NEAR_BLACK = HexColor("#2E3A52")  # Body Text — light column
MID_GREY = HexColor("#7A8599")    # Muted Text

PAGE_W, PAGE_H = A4
LEFT_W = PAGE_W * 0.35          # left column width (~35%)
MARGIN = 16                     # inner padding inside each column
GAP = 18                        # gap between right-column edge and text


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _draw_backgrounds(c: canvas.Canvas) -> None:
    """Paint the two column backgrounds for the current page."""
    c.setFillColor(DARK)
    c.rect(0, 0, LEFT_W, PAGE_H, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.rect(LEFT_W, 0, PAGE_W - LEFT_W, PAGE_H, fill=1, stroke=0)


def _wrap(text: str, font: str, size: float, max_width: float):
    """Split a string into lines that fit within ``max_width``."""
    return simpleSplit(str(text or ""), font, size, max_width)


# Values the model sometimes emits when a field is missing. Treated as empty.
_PLACEHOLDERS = {
    "", "no especificado", "no especificada", "sin nombre", "n/a", "na",
    "not specified", "unknown", "desconocido", "-", "—",
}


def _clean(value) -> str:
    """Return a trimmed string, or '' if it is a known 'missing' placeholder."""
    text = str(value or "").strip()
    return "" if text.lower() in _PLACEHOLDERS else text


def _play_triangle(c, x, y, size, color):
    """Draw a filled right-pointing play triangle (▶) with its left edge at
    (x, y), where y is the baseline. ReportLab's standard Helvetica has no
    glyph for U+25B6, so we render it as a vector path instead."""
    c.setFillColor(color)
    p = c.beginPath()
    p.moveTo(x, y)
    p.lineTo(x, y + size)
    p.lineTo(x + size * 0.9, y + size / 2)
    p.close()
    c.drawPath(p, fill=1, stroke=0)


class _Column:
    """Tracks the vertical cursor for one column with page-break support."""

    def __init__(self, c, x, width, top, bottom, on_new_page):
        self.c = c
        self.x = x
        self.width = width
        self.top = top
        self.bottom = bottom
        self.y = top
        self.on_new_page = on_new_page

    def ensure(self, needed: float) -> None:
        """Start a new page if ``needed`` vertical space is unavailable."""
        if self.y - needed < self.bottom:
            self.on_new_page()
            self.y = self.top

    def space(self, amount: float) -> None:
        self.y -= amount

    def text_block(self, text, font, size, color, leading=None, gap_after=0):
        leading = leading or size + 3
        for line in _wrap(text, font, size, self.width):
            self.ensure(leading)
            self.c.setFont(font, size)
            self.c.setFillColor(color)
            self.c.drawString(self.x, self.y - size, line)
            self.y -= leading
        if gap_after:
            self.y -= gap_after


# ---------------------------------------------------------------------------
# Section renderers
# ---------------------------------------------------------------------------
def _draw_left_header(col: _Column, candidate: dict) -> None:
    # "▶ TSOFT" brand mark — triangle drawn as a vector path.
    col.ensure(40)
    _play_triangle(col.c, col.x, col.y - 16, 14, RED)
    col.c.setFont("Helvetica-Bold", 16)
    col.c.setFillColor(WHITE)
    col.c.drawString(col.x + 20, col.y - 16, "TSOFT")
    col.y -= 44

    # Candidate name (large, bold, white). Skipped entirely when missing so the
    # PDF never shows a "No especificado" placeholder.
    name = _clean(candidate.get("name"))
    if name:
        col.text_block(name, "Helvetica-Bold", 18, WHITE,
                       leading=22, gap_after=2)
    # Title (light grey)
    title = _clean(candidate.get("title"))
    if title:
        col.text_block(title, "Helvetica", 11, LIGHT_GREY, leading=14,
                       gap_after=10)
    else:
        col.space(8)


def _left_section_label(col: _Column, label: str) -> None:
    col.ensure(26)
    col.space(8)
    col.c.setFont("Helvetica-Bold", 10.5)
    col.c.setFillColor(RED)
    col.c.drawString(col.x, col.y - 10, label.upper())
    col.y -= 18


def _draw_profile(col: _Column, candidate: dict) -> None:
    summary = candidate.get("profile_summary")
    if not summary:
        return
    _left_section_label(col, "Perfil Profesional")
    col.text_block(summary, "Helvetica", 9, WHITE, leading=13, gap_after=6)


# Mapping of technical_skills sub-keys to their human label.
_SKILL_GROUPS = [
    ("languages", "Lenguajes"),
    ("frameworks", "Frameworks & Librerías"),
    ("tools", "Herramientas"),
    ("databases", "Bases de datos"),
    ("cloud", "Cloud"),
    ("other", "Otros"),
]


def _draw_skills(col: _Column, candidate: dict) -> None:
    skills = candidate.get("technical_skills") or {}
    # Only render if at least one group has content.
    if not any(skills.get(k) for k, _ in _SKILL_GROUPS):
        return
    _left_section_label(col, "Habilidades Técnicas")
    for key, label in _SKILL_GROUPS:
        values = skills.get(key) or []
        if not values:
            continue
        col.text_block(label, "Helvetica-Bold", 9, RED, leading=12)
        col.text_block(", ".join(str(v) for v in values), "Helvetica", 9,
                       WHITE, leading=12, gap_after=5)


def _right_section_label(col: _Column, label: str) -> None:
    col.ensure(30)
    col.space(6)
    col.c.setFont("Helvetica-Bold", 13)
    col.c.setFillColor(NEAR_BLACK)
    col.c.drawString(col.x, col.y - 13, label.upper())
    col.y -= 18
    # Red underline.
    col.c.setStrokeColor(RED)
    col.c.setLineWidth(2)
    col.c.line(col.x, col.y, col.x + col.width, col.y)
    col.y -= 12


def _draw_experience(col: _Column, candidate: dict) -> None:
    experience = candidate.get("experience") or []
    if not experience:
        return
    _right_section_label(col, "Experiencia Laboral")
    for item in experience:
        company = item.get("company", "")
        period = item.get("period", "")
        role = item.get("role", "")

        # Company (bold black) + period (red) on the same baseline.
        col.ensure(16)
        col.c.setFont("Helvetica-Bold", 11)
        col.c.setFillColor(NEAR_BLACK)
        col.c.drawString(col.x, col.y - 11, company)
        if period:
            col.c.setFont("Helvetica", 9)
            col.c.setFillColor(RED)
            col.c.drawRightString(col.x + col.width, col.y - 11, period)
        col.y -= 16

        # Role / project (bold).
        if role:
            col.text_block(role, "Helvetica-Bold", 9.5, MID_GREY, leading=13,
                           gap_after=2)

        # Highlights with a red ▶ bullet.
        for hl in item.get("highlights") or []:
            bullet_indent = 12
            lines = _wrap(hl, "Helvetica", 9, col.width - bullet_indent)
            for i, line in enumerate(lines):
                col.ensure(12)
                if i == 0:
                    _play_triangle(col.c, col.x, col.y - 9, 6, RED)
                col.c.setFont("Helvetica", 9)
                col.c.setFillColor(NEAR_BLACK)
                col.c.drawString(col.x + bullet_indent, col.y - 9, line)
                col.y -= 12
        col.y -= 8


def _draw_education(col: _Column, candidate: dict) -> None:
    education = candidate.get("education") or []
    if not education:
        return
    _right_section_label(col, "Educación")
    for item in education:
        institution = item.get("institution", "")
        degree = item.get("degree", "")
        year = item.get("year", "")

        col.ensure(16)
        col.c.setFont("Helvetica-Bold", 10.5)
        col.c.setFillColor(NEAR_BLACK)
        col.c.drawString(col.x, col.y - 11, institution)
        if year:
            col.c.setFont("Helvetica", 9)
            col.c.setFillColor(RED)
            col.c.drawRightString(col.x + col.width, col.y - 11, str(year))
        col.y -= 15
        if degree:
            col.text_block(degree, "Helvetica", 9.5, MID_GREY, leading=13,
                           gap_after=6)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def generate(candidate: dict, output_path: str) -> str:
    """
    Generate the Tsoft-formatted CV PDF and write it to ``output_path``.

    Returns ``output_path``.
    """
    c = canvas.Canvas(output_path, pagesize=A4)

    def new_page():
        c.showPage()
        _draw_backgrounds(c)

    _draw_backgrounds(c)

    top = PAGE_H - MARGIN - 8
    bottom = MARGIN + 8

    left = _Column(
        c, x=MARGIN, width=LEFT_W - 2 * MARGIN,
        top=top, bottom=bottom, on_new_page=new_page,
    )
    _draw_left_header(left, candidate)
    _draw_profile(left, candidate)
    _draw_skills(left, candidate)

    right = _Column(
        c, x=LEFT_W + GAP, width=PAGE_W - LEFT_W - GAP - MARGIN,
        top=top, bottom=bottom, on_new_page=new_page,
    )
    _draw_experience(right, candidate)
    _draw_education(right, candidate)

    c.showPage()
    c.save()
    return output_path


if __name__ == "__main__":
    # Quick visual smoke test: `py services/tsoft_generator.py`
    sample = {
        "name": "Ada Lovelace",
        "title": "Senior Backend Engineer",
        "profile_summary": "Backend engineer with 8 years building scalable "
        "distributed systems and APIs.",
        "technical_skills": {
            "languages": ["Java", "Python", "Go"],
            "frameworks": ["Spring Boot", "FastAPI"],
            "tools": ["Docker", "Kubernetes", "Git"],
            "databases": ["PostgreSQL", "MongoDB"],
            "cloud": ["AWS", "GCP"],
            "other": ["Kafka"],
        },
        "experience": [
            {
                "company": "Acme Corp",
                "role": "Lead Backend Engineer",
                "period": "07/2024 – Actualidad",
                "highlights": [
                    "Designed a microservices platform serving 5M requests/day.",
                    "Reduced p99 latency by 40% through caching and query tuning.",
                ],
            },
            {
                "company": "Globex",
                "role": "Backend Engineer",
                "period": "01/2020 – 06/2024",
                "highlights": [
                    "Built event-driven pipelines on Kafka.",
                ],
            },
        ],
        "education": [
            {
                "institution": "University of London",
                "degree": "BSc Computer Science",
                "year": "2018",
            }
        ],
    }
    out = f"./tmp/{uuid4()}_sample_tsoft.pdf"
    generate(sample, out)
    print("Wrote", out)
