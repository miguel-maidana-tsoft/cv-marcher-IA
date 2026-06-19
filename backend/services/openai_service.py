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
2. Evaluate how well the candidate matches the job requirements.
3. Assign a match score from 0 to 100 (integer only).
4. Extract all structured candidate data from the CV.
5. Return a single JSON object with exactly these keys: "score", "candidate", "match_analysis".

Score criteria:
- 90-100: Excellent match, candidate exceeds requirements.
- 80-89: Good match, candidate meets most requirements.
- 60-79: Partial match, notable gaps exist.
- 0-59: Poor match, significant gaps.

"candidate" must contain: name, title, profile_summary, technical_skills (with sub-keys: languages, frameworks, tools, databases, cloud, other), experience (list of objects with: company, role, period, highlights), education (list of objects with: institution, degree, year).

"match_analysis" must contain: strengths (list of strings), gaps (list of strings), summary (string of 2-4 sentences).

Use the same language as the CV for all candidate fields. Use English for match_analysis fields.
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
