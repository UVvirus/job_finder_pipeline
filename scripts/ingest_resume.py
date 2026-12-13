"""One-off CLI to ingest resume file(s) into the ResumeProfile table.

Usage:
    python scripts/ingest_resume.py path/to/resume.pdf [more.pdf ...]

Requires ANTHROPIC_API_KEY to be set (used to structure the extracted text).
For a one-time careful manual merge (e.g. combining multiple resume variants),
see seed_resume_profile.py instead, which writes an already-structured payload
without an API call.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db import SessionLocal
from app.resume.parser import extract_text, save_profile, structure_resume_with_claude


def main(paths: list[str]) -> None:
    sources = [(Path(p).name, extract_text(p)) for p in paths]
    data = structure_resume_with_claude(sources)

    db = SessionLocal()
    try:
        profile = save_profile(
            db,
            data,
            source_filename=", ".join(Path(p).name for p in paths),
            source_format=Path(paths[0]).suffix.lstrip("."),
            raw_extracted_text="\n\n".join(text for _, text in sources),
        )
        print(f"Saved ResumeProfile id={profile.id}")
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1:])
