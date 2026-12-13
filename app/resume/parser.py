from pathlib import Path

import pypdf
from docx import Document

from app.config import settings
from app.models.resume_profile import ResumeProfile
from app.resume.schema import ResumeProfileData

_SYSTEM_PROMPT = """You are extracting structured resume data from raw resume text(s).

Rules:
- Only include information that is explicitly present in the source text(s). Never invent
  employers, titles, dates, skills, or accomplishments.
- If multiple resume versions describe the same role, merge them into ONE entry for that
  role. Combine their bullet points into a single deduplicated list: when two bullets
  describe the same underlying accomplishment with different wording, merge them into one
  accurate bullet that preserves every distinct fact/number from both versions. Keep
  bullets that appear in only one version, as long as they describe real content from that
  source text.
- Do not editorialize or add marketing language beyond what's in the source text.
- Preserve concrete numbers, tool names, and technologies exactly as written.
"""


def extract_text(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        reader = pypdf.PdfReader(str(p))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if p.suffix.lower() == ".docx":
        doc = Document(str(p))
        return "\n".join(para.text for para in doc.paragraphs)
    raise ValueError(f"Unsupported resume format: {p.suffix}")


def structure_resume_with_claude(sources: list[tuple[str, str]]) -> ResumeProfileData:
    """sources: list of (label, raw_text) pairs, e.g. multiple resume variants to merge."""
    import anthropic

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    combined = "\n\n".join(f"=== SOURCE: {label} ===\n{text}" for label, text in sources)

    tool = {
        "name": "save_resume_profile",
        "description": "Save the extracted, merged, structured resume profile.",
        "input_schema": ResumeProfileData.model_json_schema(),
    }

    message = client.messages.create(
        model="claude-sonnet-5",
        max_tokens=4096,
        system=_SYSTEM_PROMPT,
        tools=[tool],
        tool_choice={"type": "tool", "name": "save_resume_profile"},
        messages=[{"role": "user", "content": combined}],
    )

    for block in message.content:
        if block.type == "tool_use" and block.name == "save_resume_profile":
            return ResumeProfileData.model_validate(block.input)

    raise RuntimeError("Claude did not return a save_resume_profile tool call")


def save_profile(
    db,
    data: ResumeProfileData,
    source_filename: str,
    source_format: str,
    raw_extracted_text: str,
) -> ResumeProfile:
    """Persist the structured profile as the (singleton) base resume."""
    payload = {
        "summary": data.summary,
        "skills": [sg.model_dump() for sg in data.skills],
        "experience": [e.model_dump() for e in data.experience],
        "education": [e.model_dump() for e in data.education],
        "accomplishments": [a.model_dump() for a in data.accomplishments],
        "contact": data.contact.model_dump(),
        "source_filename": source_filename,
        "source_format": source_format,
        "raw_extracted_text": raw_extracted_text,
    }

    existing = db.query(ResumeProfile).first()
    if existing is None:
        existing = ResumeProfile(**payload)
        db.add(existing)
    else:
        for key, value in payload.items():
            setattr(existing, key, value)

    db.commit()
    db.refresh(existing)
    return existing
