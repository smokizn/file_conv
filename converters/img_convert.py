from __future__ import annotations

from pathlib import Path

from PIL import Image


def convert_image_format(input_path: Path, output_path: Path, target_format: str) -> None:
    """Convert one image file to a target image format."""
    with Image.open(input_path) as image:
        # JPEG does not support alpha channels; normalize for compatibility.
        if target_format.upper() in {"JPEG", "JPG"} and image.mode not in {"RGB", "L"}:
            image = image.convert("RGB")

        save_format = "JPEG" if target_format.upper() == "JPG" else target_format.upper()
        image.save(output_path, format=save_format)