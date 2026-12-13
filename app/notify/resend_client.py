import base64

from sqlalchemy.orm import Session

from app.config import settings
from app.models.job import Job
from app.models.notification import NotificationLog


def _build_html(job: Job) -> str:
    reasons = job.match_reasons or {}
    apply_html = ""
    if job.apply_links:
        links = "".join(
            f'<li><a href="{l["link"]}">Apply via {l["title"]}</a></li>' for l in job.apply_links
        )
        apply_html = f"<ul>{links}</ul>"
    else:
        apply_html = "<p>No direct apply link found.</p>"

    skills = ", ".join(job.skill_labels or [])

    return f"""
    <h2>{job.title}</h2>
    <p><strong>{job.company_name}</strong> &middot; {job.location_city or ''}
       &middot; {job.work_mode or ''}
       &middot; {job.min_experience_years}-{job.max_experience_years} yrs exp</p>
    <p>Matched because: {reasons.get('role_reason')}, experience {reasons.get('experience_reason')}</p>
    <p>Skills: {skills}</p>
    {apply_html}
    <p><a href="{job.url}">View on jobsinblr.in</a></p>
    {'<p><a href="' + job.career_site_url + '">' + job.company_name + ' career site</a></p>' if job.career_site_url else ''}
    <p>A tailored resume is attached.</p>
    """


def send_job_match_email(
    db: Session, job: Job, resume_docx: bytes | None = None
) -> NotificationLog:
    import resend

    resend.api_key = settings.resend_api_key

    params: dict = {
        "from": settings.resend_from_email,
        "to": [settings.notify_to_email],
        "subject": f"New match: {job.title} at {job.company_name}",
        "html": _build_html(job),
    }
    if resume_docx is not None:
        params["attachments"] = [
            {
                "filename": f"resume_{job.company_name}_{job.id}.docx",
                "content": base64.b64encode(resume_docx).decode("ascii"),
            }
        ]

    log = NotificationLog(job_id=job.id, channel="email")
    try:
        result = resend.Emails.send(params)
        log.status = "sent"
        log.resend_message_id = result.get("id") if isinstance(result, dict) else None
    except Exception:
        log.status = "failed"

    db.add(log)
    db.commit()
    return log
