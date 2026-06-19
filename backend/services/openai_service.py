"""
CV-to-Job-Description match analysis using the OpenAI API.
"""
import json

from openai import OpenAI

from config import settings

# The client is created lazily so that importing this module never fails on a
# missing API key — startup validation (config.settings.validate) is allowed
# to surface its descriptive error first.
_client = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=settings.OPENAI_API_KEY)
    return _client


SYSTEM_PROMPT = """You are a professional CV-to-Job-Description matching API for a recruitment firm.

Rules (follow in order):
1. Read the CV text and the Job Description text provided by the user.
2. Score each scoring dimension below independently, then compute the final score.
3. Extract all structured candidate data from the CV.
4. Return a single JSON object with exactly these keys: "score", "candidate", "match_analysis".

Scoring method (apply deterministically, do not improvise):
Rate each dimension from 0 to 100 based ONLY on evidence in the CV against the
Job Description, then take the weighted average and round to the nearest integer.

- Required technical skills & tools (weight 0.40): coverage of the must-have
  technologies, languages and frameworks the JD asks for.
- Experience relevance & seniority (weight 0.30): years, roles and
  responsibilities aligned with what the JD requires.
- Domain, responsibilities & ways of working (weight 0.15): industry,
  methodologies and scope of past work vs. the JD.
- Education, certifications & nice-to-haves (weight 0.10).
- Language & soft requirements (weight 0.05).

final_score = round(0.40*A + 0.30*B + 0.15*C + 0.10*D + 0.05*E)
Treat a requirement as unmet (do not assume) when the CV gives no clear evidence.
Be consistent: the same CV and JD must always yield the same score.

Resulting bands (for reference only): 90-100 excellent, 80-89 good,
60-79 partial, 0-59 poor.

"candidate" must contain: name, title, profile_summary, technical_skills (with sub-keys: languages, frameworks, tools, databases, cloud, other), experience (list of objects with: company, role, period, highlights), education (list of objects with: institution, degree, year).

"match_analysis" must contain: strengths (list of strings), gaps (list of strings), summary (string of 2-4 sentences).

If any field cannot be found in the CV, use an empty string "" for text fields
and an empty list [] for list fields. Never invent values and never output
placeholder text such as "No especificado", "N/A", "Unknown" or "—".

Write ALL fields in Spanish (both candidate data and match_analysis), regardless of the CV or JD language.
After the final JSON object, output nothing further."""


def build_user_prompt(cv_text: str, jd_text: str) -> str:
    return f"""CV text:
{cv_text}

---

Job Description text:
{jd_text}

Analyze the match and return the JSON object as instructed."""


def analyze_match(cv_text: str, jd_text: str) -> dict:
    """
    Call the OpenAI API to analyze how well ``cv_text`` matches ``jd_text``.

    Returns the parsed JSON object with keys: ``score``, ``candidate``,
    ``match_analysis``.

    Raises ``ValueError`` if the model output cannot be parsed as JSON.
    """
    response = _get_client().chat.completions.create(
        model=settings.OPENAI_MODEL,
        response_format={"type": "json_object"},
        # Fixed seed for best-effort reproducibility (this model does not allow
        # lowering temperature, so the seed + the scoring rubric are our main
        # levers against run-to-run variance).
        seed=7,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(cv_text, jd_text)},
        ],
    )

    raw = response.choices[0].message.content

    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError(
            f"OpenAI returned content that is not valid JSON: {raw!r}"
        ) from exc
