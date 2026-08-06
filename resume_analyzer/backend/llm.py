"""
llm.py
Handles building the analysis prompt and calling Groq's free chat completion API
(OpenAI-compatible endpoint) to analyze a resume.
"""

import os
import json
import re
import requests

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


SYSTEM_PROMPT = """You are an expert resume reviewer and ATS (Applicant Tracking System) specialist \
with 15+ years of experience in technical recruiting. You extract real information from the resume \
text given to you and give honest, specific, evidence-based feedback. You never invent facts that \
aren't in the resume — if something isn't present, you say so (empty string, empty array, or null),
you do not fabricate placeholder content.

You must respond with ONLY a valid JSON object — no markdown fences, no preamble, no explanation \
outside the JSON. Follow the exact schema you are given in the user message.
"""


def _build_user_prompt(resume_text: str, job_description: str | None) -> str:
    if job_description and job_description.strip():
        jd_block = f"""
JOB DESCRIPTION TO MATCH AGAINST:
\"\"\"
{job_description.strip()}
\"\"\"

Since a job description was provided:
- keyword_match_score, matched_keywords, missing_keywords must be based on real comparison.
- In skill_match, "required_level" should reflect how important/emphasized that skill is in the JD.
"""
    else:
        jd_block = """
No job description was provided:
- Set keyword_match_score to null, matched_keywords and missing_keywords to empty arrays.
- In skill_match, base "required_level" on how important that skill typically is for the
  candidate's apparent target role (inferred from their most recent title/experience).
"""

    return f"""Analyze the following resume and return a JSON object with EXACTLY this schema.
Extract REAL values from the resume text — do not use placeholders. If a field truly cannot be
found in the resume, use an empty string "", empty array [], or null as appropriate.

{{
  "candidate_name": "<full name as it appears on the resume, or empty string>",
  "candidate_title": "<their current or most recent job title / target role>",
  "contact": {{
    "email": "<email found in resume, or empty string>",
    "phone": "<phone found in resume, or empty string>",
    "location": "<city/region found in resume, or empty string>",
    "linkedin": "<linkedin url/handle if present, or empty string>"
  }},
  "top_skills": [<3-6 of the candidate's strongest/most emphasized skills, as short strings>],

  "overall_score": <integer 0-100, overall resume quality>,
  "ats_score": <integer 0-100, how well an ATS would parse and rank this resume>,
  "experience_score": <integer 0-100, quality/depth/relevance of work experience>,
  "education_score": <integer 0-100, strength of education/certifications section>,
  "skills_score": <integer 0-100, breadth and relevance of skills listed>,
  "readability_score": <integer 0-100, clarity and scannability of writing/layout>,
  "keyword_match_score": <integer 0-100 or null>,

  "skill_match": [
    {{"skill": "<skill name>", "required_level": <0-100>, "resume_level": <0-100 how strongly this candidate demonstrates it>}}
    ... 5-8 of the most relevant skills for this candidate's field
  ],

  "experience": [
    {{
      "period": "<e.g. '2023 - Present' exactly as written or closely paraphrased from resume>",
      "title": "<job title>",
      "company": "<company name>",
      "bullets": [<2-4 short strings summarizing key responsibilities/achievements from this role>]
    }}
    ... most recent first, include all roles found in the resume
  ],

  "education": [
    {{"degree": "<degree/program>", "institution": "<school name>", "year": "<year or year range, empty string if not stated>"}}
  ],
  "certifications": [<certifications found in resume, empty array if none>],

  "matched_keywords": [<strings from JD found in resume>],
  "missing_keywords": [<important strings from JD NOT found in resume>],
  "keyword_heatmap": [
    {{"keyword": "<important skill/tool/domain term found in the resume>", "weight": <1-5, how prominent/repeated it is>}}
    ... 6-10 terms
  ],

  "strengths": [<3-6 short specific strengths of this resume>],
  "weaknesses": [<3-6 short specific weaknesses>],
  "red_flags": [<real concerns like employment gaps, job hopping, unexplained short stints, vague titles — empty array if none found. Do not invent gaps that aren't evidenced by the dates given.>],
  "formatting_issues": [<formatting/ATS-parsing issues found, empty array if none>],
  "suggestions": [<4-8 short specific, actionable improvement suggestions>],
  "summary": "<2-3 sentence overall verdict>"
}}

Scoring guidance:
- overall_score: weigh content quality, quantified impact (numbers/metrics), clarity, relevance.
- ats_score: penalize tables, columns, graphics, unusual fonts/headers, missing standard sections,
  contact info issues, and non-standard section names that ATS software struggles to parse.
- Ground every score and list item in actual resume content — reference real details, not generic advice.
- red_flags must only include things actually evidenced in the text (e.g. a visible date gap between
  two roles, very short tenures). Never claim a gap or issue that isn't supported by the dates given.

{jd_block}

RESUME TEXT:
\"\"\"
{resume_text.strip()}
\"\"\"

Return ONLY the JSON object, nothing else."""


def analyze_resume(resume_text: str, job_description: str | None) -> dict:
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not set. Copy backend/.env.example to backend/.env and add your "
            "free key from https://console.groq.com/keys"
        )

    model = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_prompt(resume_text, job_description)},
        ],
        "temperature": 0.25,
        "max_tokens": 3000,
        "response_format": {"type": "json_object"},
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    response = requests.post(GROQ_URL, headers=headers, json=payload, timeout=75)

    if response.status_code != 200:
        raise RuntimeError(f"Groq API error ({response.status_code}): {response.text}")

    data = response.json()
    raw_content = data["choices"][0]["message"]["content"]

    parsed = _safe_parse_json(raw_content)
    return _apply_defaults(parsed)


def _safe_parse_json(raw_content: str) -> dict:
    """Groq with response_format=json_object should return clean JSON, but we
    defensively strip markdown fences and pull out the first {...} block just in case."""
    cleaned = raw_content.strip()
    cleaned = re.sub(r"^```(json)?", "", cleaned).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise RuntimeError("Could not parse a valid JSON response from the LLM.")


def _apply_defaults(data: dict) -> dict:
    """Fill in safe defaults for any field the model omitted, so the frontend never
    has to guard against missing keys."""
    defaults = {
        "candidate_name": "",
        "candidate_title": "",
        "contact": {"email": "", "phone": "", "location": "", "linkedin": ""},
        "top_skills": [],
        "overall_score": None,
        "ats_score": None,
        "experience_score": None,
        "education_score": None,
        "skills_score": None,
        "readability_score": None,
        "keyword_match_score": None,
        "skill_match": [],
        "experience": [],
        "education": [],
        "certifications": [],
        "matched_keywords": [],
        "missing_keywords": [],
        "keyword_heatmap": [],
        "strengths": [],
        "weaknesses": [],
        "red_flags": [],
        "formatting_issues": [],
        "suggestions": [],
        "summary": "",
    }
    for key, default_value in defaults.items():
        if key not in data or data[key] is None:
            data[key] = default_value
    if isinstance(data.get("contact"), dict):
        for c_key in ("email", "phone", "location", "linkedin"):
            data["contact"].setdefault(c_key, "")
    return data
