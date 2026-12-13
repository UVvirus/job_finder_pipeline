from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ApplyAttempt(Base):
    __tablename__ = "apply_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"), index=True)

    tier: Mapped[str] = mapped_column(String(30))
    ats_board_token: Mapped[str | None] = mapped_column(String(150), nullable=True)
    ats_posting_id: Mapped[str | None] = mapped_column(String(150), nullable=True)
    ats_posting_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    tailored_resume_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    tailored_resume_summary: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    prefilled_form_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    status: Mapped[str] = mapped_column(String(30), default="pending_review")
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
