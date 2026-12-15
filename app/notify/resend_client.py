import base64

from sqlalchemy.orm import Session

from app.config import settings
from app.models.job import Job
from app.models.notification import NotificationLog


def _build_job_section_html(job: Job) -> str:
    reasons = job.match_reasons or {}
    if job.apply_links:
        links = "".join(
            f'<li><a href="{l["link"]}">Apply via {l["title"]}</a></li>' for l in job.apply_links
        )
        apply_html = f"<ul>{links}</ul>"
    else:
        apply_html = "<p>No direct apply link found.</p>"

    skills = ", ".join(job.skill_labels or [])

    return f"""
    <hr>
    <h3>{job.title}</h3>
    <p><strong>{job.company_name}</strong> &middot; {job.location_city or ''}
       &middot; {job.work_mode or ''}
       &middot; {job.min_experience_years}-{job.max_experience_years} yrs exp</p>
    <p>Matched because: {reasons.get('role_reason')}, experience {reasons.get('experience_reason')}</p>
    <p>Skills: {skills}</p>
    {apply_html}
    <p><a href="{job.url}">View on jobsinblr.in</a></p>
    {'<p><a href="' + job.career_site_url + '">' + job.company_name + ' career site</a></p>' if job.career_site_url else ''}
    <p>Tailored resume attached: resume_{job.company_name}_{job.id}.docx</p>
    """


def send_digest_email(db: Session, items: list[tuple[Job, bytes]]) -> dict:
    """Send ONE email covering every job in `items`, each with its own tailored
    resume attachment. Keeps us well under Resend's free-tier daily email cap
    regardless of how many jobs match in a given scrape run.
    """
    if not items:
        return {"status": "skipped_empty", "resend_message_id": None}

    import resend

    resend.api_key = settings.resend_api_key

    count = len(items)
    subject = f"{count} new job match{'es' if count != 1 else ''}"
    sections = "".join(_build_job_section_html(job) for job, _ in items)
    html = f"<h2>{subject}</h2>{sections}"

    attachments = [
        {
            "filename": f"resume_{job.company_name}_{job.id}.docx",
            "content": base64.b64encode(docx_bytes).decode("ascii"),
        }
        for job, docx_bytes in items
    ]

    params = {
        "from": settings.resend_from_email,
        "to": [settings.notify_to_email],
        "subject": subject,
        "html": html,
        "attachments": attachments,
    }

    status = "sent"
    message_id = None
    try:
        result = resend.Emails.send(params)
        message_id = result.get("id") if isinstance(result, dict) else None
    except Exception:
        status = "failed"

    for job, _ in items:
        db.add(
            NotificationLog(
                job_id=job.id,
                channel="email",
                status=status,
                resend_message_id=message_id,
            )
        )
    db.commit()

    return {"status": status, "resend_message_id": message_id}
