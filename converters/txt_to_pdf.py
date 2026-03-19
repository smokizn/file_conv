from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas


def convert_txt_to_pdf(input_path: Path, output_path: Path) -> None:
    """Convert a text file into a basic multi-page PDF."""
    pdf = canvas.Canvas(str(output_path), pagesize=LETTER)
    width, height = LETTER

    left_margin = 40
    top_margin = 40
    line_height = 14

    y = height - top_margin

    with input_path.open("r", encoding="utf-8", errors="replace") as text_file:
        for raw_line in text_file:
            line = raw_line.rstrip("\n")

            if y <= top_margin:
                pdf.showPage()
                y = height - top_margin

            # Keep line rendering simple for MVP; long lines may clip.
            pdf.drawString(left_margin, y, line)
            y -= line_height

    pdf.save()
