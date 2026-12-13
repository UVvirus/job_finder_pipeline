import re

from sqlalchemy.orm import Session

from app.models.job import Job

# User's target criteria: Backend/Full-Stack roles mentioning Python, or
# "AI security engineer" / "forward deployed engineer" titles/keywords.
_PYTHON_RE = re.compile(r"\bpython\b", re.IGNORECASE)
_BACKEND_FULLSTACK_TITLE_RE = re.compile(
    r"\b(backend|back-end|full[- ]?stack|software engineer)\b", re.IGNORECASE
)
_AI_SECURITY_RE = re.compile(r"\bai\b.{0,20}\bsecurity\b|\bsecurity\b.{0,20}\bai\b", re.IGNORECASE)
_FORWARD_DEPLOYED_RE = re.compile(r"forward[- ]deployed", re.IGNORECASE)

EXPERIENCE_RANGE_MIN_YEARS = 4
EXPERIENCE_RANGE_MAX_YEARS = 6


def _combined_text(job: Job) -> str:
    skills = " ".join(job.skill_labels or [])
    return f"{job.title}\n{job.description_text}\n{skills}"


def match_role(job: Job) -> tuple[bool, str | None]:
    text = _combined_text(job)

    if _AI_SECURITY_RE.search(job.title) or _AI_SECURITY_RE.search(text):
        return True, "ai_security_engineer"

    if _FORWARD_DEPLOYED_RE.search(text):
        return True, "forward_deployed_engineer"

    if _BACKEND_FULLSTACK_TITLE_RE.search(job.title) and _PYTHON_RE.search(text):
        return True, "backend_fullstack_python"

    return False, None


def match_experience(job: Job) -> tuple[bool, str]:
    if job.min_experience_years is None and job.max_experience_years is None:
        return False, "experience_unknown"

    job_min = job.min_experience_years if job.min_experience_years is not None else job.max_experience_years
    job_max = job.max_experience_years if job.max_experience_years is not None else job.min_experience_years

    overlaps = job_max >= EXPERIENCE_RANGE_MIN_YEARS and job_min <= EXPERIENCE_RANGE_MAX_YEARS
    return overlaps, "in_range" if overlaps else "out_of_range"


def evaluate(job: Job) -> tuple[bool, dict]:
    role_ok, role_reason = match_role(job)
    exp_ok, exp_reason = match_experience(job)

    reasons = {
        "role": role_ok,
        "role_reason": role_reason,
        "experience": exp_ok,
        "experience_reason": exp_reason,
    }
    return role_ok and exp_ok, reasons


def run_match_pass(db: Session) -> dict:
    """Re-evaluate matched/match_reasons for every stored job, without re-scraping."""
    jobs = db.query(Job).all()
    matched_count = 0
    for job in jobs:
        matched, reasons = evaluate(job)
        job.matched = matched
        job.match_reasons = reasons
        if matched:
            matched_count += 1
    db.commit()
    return {"total": len(jobs), "matched": matched_count}
