from pydantic import BaseModel


class Contact(BaseModel):
    name: str
    email: str | None = None
    phone: str | None = None
    linkedin: str | None = None
    links: list[str] = []


class SkillGroup(BaseModel):
    category: str
    items: list[str]


class ExperienceEntry(BaseModel):
    title: str
    company: str
    client_or_product: str | None = None
    location: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    bullets: list[str]


class EducationEntry(BaseModel):
    degree: str
    institution: str
    detail: str | None = None
    date: str | None = None


class Accomplishment(BaseModel):
    title: str
    issuer: str | None = None
    detail: str | None = None


class ResumeProfileData(BaseModel):
    """Structured shape persisted into the ResumeProfile table's JSON columns."""

    summary: str
    skills: list[SkillGroup]
    experience: list[ExperienceEntry]
    education: list[EducationEntry]
    accomplishments: list[Accomplishment] = []
    contact: Contact
