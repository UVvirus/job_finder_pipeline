import re
from datetime import datetime

from bs4 import BeautifulSoup

from app.scraper import api_client

_EXPERIENCE_RANGE_RE = re.compile(r"(\d+)\s*(?:to|-|–)\s*(\d+)\s*\+?\s*years?", re.IGNORECASE)
_EXPERIENCE_PLUS_RE = re.compile(r"(\d+)\s*\+\s*years?", re.IGNORECASE)
_EXPERIENCE_SINGLE_RE = re.compile(r"(\d+)\s*years?\s*(?:of\s+)?experience", re.IGNORECASE)


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _strip_html(html: str) -> str:
    return BeautifulSoup(html, "html.parser").get_text(separator=" ", strip=True)


def _heuristic_experience_years(description_text: str) -> tuple[int | None, int | None]:
    m = _EXPERIENCE_RANGE_RE.search(description_text)
    if m:
        return int(m.group(1)), int(m.group(2))

    m = _EXPERIENCE_PLUS_RE.search(description_text)
    if m:
        years = int(m.group(1))
        return years, None

    m = _EXPERIENCE_SINGLE_RE.search(description_text)
    if m:
        years = int(m.group(1))
        return years, years

    return None, None


def parse_job(job_id: str) -> dict | None:
    """Fetch /api/v1/jobs/{id}/public and normalize it into Job model fields."""
    detail = api_client.get_job_detail(job_id)
    if detail is None:
        return None

    job = detail.get("job") or {}
    company = detail.get("company") or {}

    description_html = job.get("description", "")
    description_text = _strip_html(description_html)

    min_exp = job.get("minExperience")
    max_exp = job.get("maxExperience")
    experience_source = "structured" if min_exp is not None or max_exp is not None else "unknown"
    if min_exp is None and max_exp is None:
        min_exp, max_exp = _heuristic_experience_years(description_text)
        if min_exp is not None:
            experience_source = "heuristic"

    locations = job.get("locations") or []
    first_location = locations[0] if locations else {}

    return {
        "source": "jobsinblr",
        "external_id": str(job.get("id", job_id)),
        "url": f"https://jobsinblr.in/job/{job_id}/{job.get('slug', '')}",
        "title": job.get("title", ""),
        "company_name": company.get("name") or job.get("company", ""),
        "company_slug": company.get("slug"),
        "company_logo": company.get("logo"),
        "career_site_url": company.get("careerSite"),
        "description_html": description_html,
        "description_text": description_text,
        "employment_type": job.get("employmentType"),
        "work_mode": job.get("workMode"),
        "date_posted": _parse_datetime(job.get("metadataPostedAt")),
        "valid_through": None,
        "location_city": first_location.get("city"),
        "location_region": first_location.get("state"),
        "location_country": first_location.get("country"),
        "min_experience_years": min_exp,
        "max_experience_years": max_exp,
        "experience_source": experience_source,
        "skill_labels": job.get("skillLabels"),
        "apply_links": job.get("applyLinks"),
        "via_source": job.get("via"),
        "raw_api_detail": detail,
    }
