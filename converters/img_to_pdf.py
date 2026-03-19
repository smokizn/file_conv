from __future__ import annotations

from pathlib import Path

from PIL import Image


def convert_img_to_pdf(input_path: Path, output_path: Path) -> None:
    """Convert a single image file to a PDF document."""
    with Image.open(input_path) as image:
        # PDF output expects RGB for reliable cross-platform behavior.
        if image.mode != "RGB":
            image = image.convert("RGB")

        image.save(output_path, "PDF", resolution=100.0)
