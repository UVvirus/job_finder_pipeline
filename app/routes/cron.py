from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.scraper.pipeline import run_batch

router = APIRouter()


def _verify_cron_secret(authorization: str | None = Header(default=None)) -> None:
    if not settings.cron_secret:
        # No secret configured (local dev) — allow unauthenticated calls.
        return
    expected = f"Bearer {settings.cron_secret}"
    if authorization != expected:
        raise HTTPException(status_code=401, detail="Invalid cron secret")


@router.post("/api/cron/scrape", dependencies=[Depends(_verify_cron_secret)])
def scrape_batch(db: Session = Depends(get_db)):
    return run_batch(db)
