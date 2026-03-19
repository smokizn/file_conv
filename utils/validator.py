from __future__ import annotations

from pathlib import Path

from converters.registry import (
    CONVERSION_RULES,
    SUPPORTED_INPUT_EXTENSIONS,
    list_available_targets,
)


def validate_input_file(input_path: Path) -> None:
    """Raise a ValueError when the input file path is invalid."""
    if not input_path.exists():
        raise ValueError(f"Input file does not exist: {input_path}")
    if not input_path.is_file():
        raise ValueError(f"Input path is not a file: {input_path}")


def detect_input_type(input_path: Path) -> str:
    """Return a simplified input group string based on extension."""
    extension = input_path.suffix.lower()

    if extension not in SUPPORTED_INPUT_EXTENSIONS:
        raise ValueError(
            "Unsupported input format: "
            f"{extension or '[no extension]'}. "
            f"Supported: {', '.join(sorted(SUPPORTED_INPUT_EXTENSIONS))}"
        )

    if extension in {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff"}:
        return "image"

    if extension == ".pdf":
        return "pdf"

    if extension in {".txt", ".md", ".csv", ".log"}:
        return "text"

    raise ValueError(f"Unable to detect input type for: {input_path}")


def validate_output_file(output_path: Path, input_path: Path | None = None) -> None:
    """Ensure output extension is supported and valid for selected input."""
    output_ext = output_path.suffix.lower()
    if not output_ext:
        raise ValueError(f"Output file must include an extension: {output_path}")

    if input_path is None:
        return

    input_ext = input_path.suffix.lower()
    if (input_ext, output_ext) not in CONVERSION_RULES:
        options = ", ".join(list_available_targets(input_ext)) or "none"
        raise ValueError(
            f"Unsupported output '{output_ext}' for input '{input_ext}'. Available: {options}"
        )
