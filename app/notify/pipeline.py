import logging

from sqlalchemy.orm import Session

from app.models.application import ApplyAttempt
from app.models.job import Job
from app.models.resume_profile import ResumeProfile
from app.notify.resend_client import send_job_match_email
from app.tailoring.engine import tailor_resume
from app.tailoring.render import render_docx

logger = logging.getLogger(__name__)


def notify_new_matches(db: Session, job_ids: list[int]) -> dict:
    """Tailor a resume + email a notification for matched jobs not yet notified."""
    profile = db.query(ResumeProfile).first()
    if profile is None:
        logger.warning("No ResumeProfile configured — skipping tailoring/notification")
        return {"attempted": 0, "sent": 0, "skipped_no_profile": True}

    already_notified_ids = {
        row.job_id
        for row in db.query(ApplyAttempt.job_id).filter(ApplyAttempt.job_id.in_(job_ids)).all()
    }

    attempted = 0
    sent = 0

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

        log = send_job_match_email(db, job, resume_docx=docx_bytes)

        db.add(
            ApplyAttempt(
                job_id=job_id,
                tier="tier_a_notified",
                tailored_resume_summary=tailored.model_dump(),
                status="notified" if log.status == "sent" else "failed",
            )
        )
        db.commit()
        if log.status == "sent":
            sent += 1

    return {"attempted": attempted, "sent": sent, "skipped_no_profile": False}
