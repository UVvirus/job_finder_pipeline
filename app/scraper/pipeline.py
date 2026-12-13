import logging

from sqlalchemy.orm import Session

from app.config import settings
from app.matcher import filters as matcher
from app.models.job import Job
from app.models.scraper_state import ScraperState
from app.notify.pipeline import notify_new_matches
from app.scraper import api_client
from app.scraper.job_parser import parse_job

logger = logging.getLogger(__name__)

STATE_KEY = "jobsinblr"


def _get_or_create_state(db: Session) -> ScraperState:
    state = db.query(ScraperState).filter_by(key=STATE_KEY).one_or_none()
    if state is None:
        state = ScraperState(key=STATE_KEY, hub_index=0, page=1)
        db.add(state)
        db.flush()
    return state


def _upsert_job(db: Session, fields: dict) -> tuple[bool, Job]:
    """Returns (created, job) — created=True if a new Job row was inserted."""
    existing = db.query(Job).filter_by(external_id=fields["external_id"]).one_or_none()
    if existing is None:
        job = Job(**fields)
        db.add(job)
        created = True
    else:
        for key, value in fields.items():
            setattr(existing, key, value)
        job = existing
        created = False

    job.matched, job.match_reasons = matcher.evaluate(job)
    db.flush()
    return created, job


def run_batch(db: Session) -> dict:
    """Process one bounded page of one hub, advancing a resumable cursor.

    Bounded so a single invocation stays well under Vercel's ~230s HTTP response
    ceiling; repeated calls (e.g. from the daily cron) walk through all configured
    hubs/pages over time.
    """
    hubs = settings.scraper_hubs
    state = _get_or_create_state(db)

    hub = hubs[state.hub_index % len(hubs)]
    listing = api_client.list_hub_jobs(hub, page=state.page, limit=settings.scraper_page_size)
    job_ids = [str(j["id"]) for j in listing.get("jobs", [])]
    total_pages = listing.get("pages", 1)

    processed = 0
    created = 0
    updated = 0
    errors = 0
    matched_job_ids: list[int] = []

    for job_id in job_ids:
        try:
            fields = parse_job(job_id)
        except Exception:
            logger.exception("Failed to parse job %s", job_id)
            errors += 1
            continue

        if fields is None:
            errors += 1
            continue

        processed += 1
        was_created, job = _upsert_job(db, fields)
        if was_created:
            created += 1
        else:
            updated += 1
        if job.matched:
            matched_job_ids.append(job.id)

    if state.page >= total_pages:
        state.hub_index = (state.hub_index + 1) % len(hubs)
        state.page = 1
    else:
        state.page += 1

    db.commit()

    notify_result = notify_new_matches(db, matched_job_ids) if matched_job_ids else {
        "attempted": 0,
        "sent": 0,
        "skipped_no_profile": False,
    }

    return {
        "hub": hub,
        "total_pages": total_pages,
        "processed": processed,
        "created": created,
        "updated": updated,
        "errors": errors,
        "next_hub_index": state.hub_index,
        "next_page": state.page,
        "notify": notify_result,
    }
