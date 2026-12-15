import io

from docx import Document
from docx.shared import Inches, Pt

from app.tailoring.schema import TailoredResumeData


def _tighten_layout(doc: Document) -> None:
    """Reclaim vertical space python-docx's defaults waste — smaller margins,
    compact heading spacing — so trimmed content actually fits on 1-2 pages
    instead of being padded out by whitespace.
    """
    section = doc.sections[0]
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    normal = doc.styles["Normal"]
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.0

    title = doc.styles["Title"]
    title.font.size = Pt(16)
    title.paragraph_format.space_before = Pt(0)
    title.paragraph_format.space_after = Pt(2)

    heading1 = doc.styles["Heading 1"]
    heading1.font.size = Pt(11)
    heading1.paragraph_format.space_before = Pt(8)
    heading1.paragraph_format.space_after = Pt(2)

    bullet = doc.styles["List Bullet"]
    bullet.font.size = Pt(10.5)
    bullet.paragraph_format.space_before = Pt(0)
    bullet.paragraph_format.space_after = Pt(1)


def render_docx(data: TailoredResumeData) -> bytes:
    doc = Document()
    _tighten_layout(doc)

    doc.add_heading(data.contact.name, level=0)

    contact_bits = [b for b in [data.contact.email, data.contact.phone, data.contact.linkedin] if b]
    contact_bits.extend(data.contact.links)
    doc.add_paragraph(" | ".join(contact_bits))

    doc.add_heading("Summary", level=1)
    doc.add_paragraph(data.summary)

    doc.add_heading("Skills", level=1)
    for group in data.skills:
        p = doc.add_paragraph()
        p.add_run(f"{group.category}: ").bold = True
        p.add_run(", ".join(group.items))

    doc.add_heading("Experience", level=1)
    for entry in data.experience:
        p = doc.add_paragraph()
        p.add_run(f"{entry.title}, {entry.company}").bold = True
        date_range = " – ".join(filter(None, [entry.start_date, entry.end_date]))
        meta_bits = [b for b in [entry.client_or_product, entry.location, date_range] if b]
        if meta_bits:
            meta_p = doc.add_paragraph()
            meta_p.add_run(" | ".join(meta_bits)).italic = True
        for bullet in entry.bullets:
            doc.add_paragraph(bullet, style="List Bullet")

    if data.education:
        doc.add_heading("Education", level=1)
        for edu in data.education:
            p = doc.add_paragraph()
            p.add_run(f"{edu.degree}, {edu.institution}").bold = True
            detail_bits = [b for b in [edu.detail, edu.date] if b]
            if detail_bits:
                doc.add_paragraph(" | ".join(detail_bits))

    if data.accomplishments:
        doc.add_heading("Accomplishments", level=1)
        for acc in data.accomplishments:
            p = doc.add_paragraph()
            label = f"{acc.title}, {acc.issuer}" if acc.issuer else acc.title
            p.add_run(label).bold = True
            if acc.detail:
                doc.add_paragraph(acc.detail)

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
