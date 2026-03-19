from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader


def convert_pdf_to_txt(input_path: Path, output_path: Path) -> None:
    """Extract text content from all pages of a PDF into a plain text file."""
    reader = PdfReader(str(input_path))
    chunks: list[str] = []

    for page in reader.pages:
        chunks.append((page.extract_text() or "").rstrip())

    output_text = "\n\n".join(chunks).strip()
    output_path.write_text(output_text + "\n" if output_text else "", encoding="utf-8")