import logging

from sqlalchemy.orm import Session

from app.models.application import ApplyAttempt
from app.models.job import Job
from app.models.resume_profile import ResumeProfile
from app.notify.resend_client import send_digest_email
from app.tailoring.engine import tailor_resume
from app.tailoring.render import render_docx

logger = logging.getLogger(__name__)


def notify_new_matches(db: Session, job_ids: list[int]) -> dict:
    """Tailor resumes for matched jobs not yet notified, then send ONE digest
    email covering all of them (instead of one email per job) — keeps us well
    under Resend's free-tier 100/day cap regardless of batch size.
    """
    profile = db.query(ResumeProfile).first()
    if profile is None:
        logger.warning("No ResumeProfile configured — skipping tailoring/notification")
        return {"attempted": 0, "sent": 0, "skipped_no_profile": True}

    already_notified_ids = {
        row.job_id
        for row in db.query(ApplyAttempt.job_id).filter(ApplyAttempt.job_id.in_(job_ids)).all()
    }

    attempted = 0
    items = []  # (job, tailored, docx_bytes)

    for job_id in job_ids:
        if job_id in already_notified_ids:
            continue

        job = db.get(Job, job_id)
        if job is None or not job.matched:
            continue

        attempted += 1
        try:
            tailored = tailor_resume(job, profile)
            docx_bytes = render_docx(tailored)
        except Exception:
            logger.exception("Tailoring failed for job %s", job_id)
            db.add(ApplyAttempt(job_id=job_id, tier="tier_a_notified", status="failed"))
            db.commit()
            continue

        items.append((job, tailored, docx_bytes))

    sent = 0
    if items:
        result = send_digest_email(db, [(job, docx) for job, _, docx in items])
        for job, tailored, _ in items:
            db.add(
                ApplyAttempt(
                    job_id=job.id,
                    tier="tier_a_notified",
                    tailored_resume_summary=tailored.model_dump(),
                    status="notified" if result["status"] == "sent" else "failed",
                )
            )
        db.commit()
        if result["status"] == "sent":
            sent = len(items)

    return {"attempted": attempted, "sent": sent, "digest_jobs": len(items), "skipped_no_profile": False}
