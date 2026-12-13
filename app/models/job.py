from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    source: Mapped[str] = mapped_column(String(50), default="jobsinblr")
    external_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    url: Mapped[str] = mapped_column(String(500))

    title: Mapped[str] = mapped_column(String(300))
    company_name: Mapped[str] = mapped_column(String(300), index=True)
    company_slug: Mapped[str | None] = mapped_column(String(300), nullable=True)
    company_logo: Mapped[str | None] = mapped_column(String(600), nullable=True)
    career_site_url: Mapped[str | None] = mapped_column(String(600), nullable=True)

    description_html: Mapped[str] = mapped_column(Text)
    description_text: Mapped[str] = mapped_column(Text)

    employment_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    work_mode: Mapped[str | None] = mapped_column(String(20), nullable=True)
    date_posted: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    valid_through: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    location_city: Mapped[str | None] = mapped_column(String(150), nullable=True)
    location_region: Mapped[str | None] = mapped_column(String(150), nullable=True)
    location_country: Mapped[str | None] = mapped_column(String(100), nullable=True)

    min_experience_years: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_experience_years: Mapped[int | None] = mapped_column(Integer, nullable=True)
    experience_source: Mapped[str] = mapped_column(String(20), default="unknown")

    skill_labels: Mapped[list | None] = mapped_column(JSON, nullable=True)
    apply_links: Mapped[list | None] = mapped_column(JSON, nullable=True)
    via_source: Mapped[str | None] = mapped_column(String(50), nullable=True)

    raw_api_detail: Mapped[dict] = mapped_column(JSON)

    matched: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    match_reasons: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    scraped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )
