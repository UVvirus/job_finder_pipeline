from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.job import Job

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

PAGE_SIZE = 20


@router.get("/")
def job_list(request: Request, page: int = 1, matched: int = 0, db: Session = Depends(get_db)):
    page = max(page, 1)
    query = db.query(Job)
    if matched:
        query = query.filter(Job.matched.is_(True))

    total = query.with_entities(func.count(Job.id)).scalar()
    jobs = (
        query.order_by(Job.date_posted.desc().nullslast(), Job.scraped_at.desc())
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
        .all()
    )
    has_next = page * PAGE_SIZE < total
    return templates.TemplateResponse(
        request,
        "job_list.html",
        {"jobs": jobs, "total": total, "page": page, "has_next": has_next, "matched_only": bool(matched)},
    )


@router.get("/jobs/{job_id}")
def job_detail(request: Request, job_id: int, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return templates.TemplateResponse(request, "job_detail.html", {"job": job})
