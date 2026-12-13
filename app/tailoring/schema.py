from pydantic import BaseModel

from app.resume.schema import Accomplishment, Contact, EducationEntry, ExperienceEntry, SkillGroup


class TailoredResumeData(BaseModel):
    summary: str
    skills: list[SkillGroup]
    experience: list[ExperienceEntry]
    education: list[EducationEntry]
    accomplishments: list[Accomplishment] = []
    contact: Contact
    change_log: list[str] = []
