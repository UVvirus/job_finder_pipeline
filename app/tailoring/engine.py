import json

from app.config import settings
from app.models.job import Job
from app.models.resume_profile import ResumeProfile
from app.tailoring.prompts import SYSTEM_PROMPT
from app.tailoring.schema import TailoredResumeData


def _base_profile_json(profile: ResumeProfile) -> str:
    return json.dumps(
        {
            "summary": profile.summary,
            "skills": profile.skills,
            "experience": profile.experience,
            "education": profile.education,
            "accomplishments": profile.accomplishments,
            "contact": profile.contact,
        },
        indent=2,
    )


def tailor_resume(job: Job, profile: ResumeProfile) -> TailoredResumeData:
    import anthropic

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    user_content = (
        f"CANDIDATE BASE PROFILE:\n{_base_profile_json(profile)}\n\n"
        f"TARGET JOB:\nTitle: {job.title}\nCompany: {job.company_name}\n"
        f"Description:\n{job.description_text}"
    )

    tool = {
        "name": "save_tailored_resume",
        "description": "Save the tailored resume content for this job.",
        "input_schema": TailoredResumeData.model_json_schema(),
    }

    message = client.messages.create(
        model="claude-sonnet-5",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        tools=[tool],
        tool_choice={"type": "tool", "name": "save_tailored_resume"},
        messages=[{"role": "user", "content": user_content}],
    )

    for block in message.content:
        if block.type == "tool_use" and block.name == "save_tailored_resume":
            return TailoredResumeData.model_validate(block.input)

    raise RuntimeError("Claude did not return a save_tailored_resume tool call")
