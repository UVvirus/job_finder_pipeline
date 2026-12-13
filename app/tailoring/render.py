import io

from docx import Document
from docx.shared import Pt

from app.tailoring.schema import TailoredResumeData


def render_docx(data: TailoredResumeData) -> bytes:
    doc = Document()

    style = doc.styles["Normal"]
    style.font.size = Pt(10.5)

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
