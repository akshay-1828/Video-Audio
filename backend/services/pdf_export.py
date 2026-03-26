"""
pdf_export.py — Export structured notes to a clean PDF document.

Uses fpdf2 to generate a professional-looking PDF with sections
for Summary, Key Points, Timestamps, and Action Items.
"""

import os
import uuid
from fpdf import FPDF
from config import settings

def clean_text(text: str) -> str:
    """Clean text so it doesn't crash FPDF latin-1 encoding."""
    if not isinstance(text, str):
        text = str(text)
    # Replace common unicode formatting chars with ascii equivalents
    text = text.replace('\u2018', "'").replace('\u2019', "'")
    text = text.replace('\u201c', '"').replace('\u201d', '"')
    text = text.replace('\u2013', '-').replace('\u2014', '-')
    text = text.replace('\u2026', '...')
    
    # Strip or replace any remaining unsupported characters with ?
    return text.encode('latin-1', 'replace').decode('latin-1')


class NotesPDF(FPDF):
    """Custom PDF class with headers and footers for the notes document."""

    def header(self):
        """Page header with app title."""
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(50, 50, 150)
        self.cell(0, 10, "Video Note Extractor", new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(5)

    def footer(self):
        """Page footer with page number."""
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title: str):
        """Add a styled section heading."""
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(30, 30, 100)
        self.cell(0, 10, clean_text(title), new_x="LMARGIN", new_y="NEXT")
        # Underline
        self.set_draw_color(100, 100, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def body_text(self, text: str):
        """Add body text with word wrapping."""
        self.set_font("Helvetica", "", 10)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 6, clean_text(text))
        self.ln(3)

    def bullet_item(self, text: str):
        """Add a bullet point item."""
        self.set_font("Helvetica", "", 10)
        self.set_text_color(40, 40, 40)
        # Replacing unicode bullet with a simple hyphen to prevent encoding errors
        self.cell(8, 6, "-")
        self.multi_cell(0, 6, clean_text(text))
        self.ln(1)


def export_notes_to_pdf(notes: dict, video_title: str = "Video Notes") -> str:
    """
    Generate a PDF document from structured notes.
    """
    pdf = NotesPDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    # ── Title ──
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 12, clean_text(video_title), new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(8)

    # ── Summary ──
    if notes.get("summary"):
        pdf.section_title("Summary")
        pdf.body_text(notes["summary"])
        pdf.ln(5)

    # ── Key Points ──
    if notes.get("key_points"):
        pdf.section_title("Key Points")
        for point in notes["key_points"]:
            pdf.bullet_item(point)
        pdf.ln(5)

    # ── Timestamps ──
    if notes.get("timestamps"):
        pdf.section_title("Important Timestamps")
        for ts in notes["timestamps"]:
            if isinstance(ts, dict):
                time_str = ts.get("time", "")
                desc = ts.get("description", "")
                pdf.bullet_item(f"[{time_str}]  {desc}")
            else:
                pdf.bullet_item(str(ts))
        pdf.ln(5)

    # ── Action Items ──
    if notes.get("action_items"):
        pdf.section_title("Action Items")
        for i, item in enumerate(notes["action_items"], 1):
            pdf.bullet_item(f"{i}. {item}")

    # Save to temp directory
    filename = f"notes_{uuid.uuid4().hex[:8]}.pdf"
    filepath = os.path.join(settings.UPLOAD_DIR, filename)
    pdf.output(filepath)

    return filepath
