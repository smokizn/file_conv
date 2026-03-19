from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from converters.img_convert import convert_image_format
from converters.img_to_pdf import convert_img_to_pdf
from converters.pdf_to_txt import convert_pdf_to_txt
from converters.txt_to_pdf import convert_txt_to_pdf

ConverterFunc = Callable[[Path, Path], None]

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff"}
TEXT_LIKE_EXTENSIONS = {".txt", ".md", ".csv", ".log"}


@dataclass(frozen=True)
class ConversionRule:
    source_ext: str
    target_ext: str
    handler: ConverterFunc
    label: str


def _image_handler(target_ext: str) -> ConverterFunc:
    target_format = target_ext.lstrip(".")

    def _run(input_path: Path, output_path: Path) -> None:
        convert_image_format(input_path, output_path, target_format)

    return _run


def _copy_text_file(input_path: Path, output_path: Path) -> None:
    content = input_path.read_text(encoding="utf-8", errors="replace")
    output_path.write_text(content, encoding="utf-8")


def _build_rules() -> dict[tuple[str, str], ConversionRule]:
    rules: dict[tuple[str, str], ConversionRule] = {}

    for source_ext in IMAGE_EXTENSIONS:
        rules[(source_ext, ".pdf")] = ConversionRule(
            source_ext=source_ext,
            target_ext=".pdf",
            handler=convert_img_to_pdf,
            label=f"{source_ext} to PDF",
        )

    for source_ext in IMAGE_EXTENSIONS:
        for target_ext in IMAGE_EXTENSIONS:
            if source_ext == target_ext:
                continue
            rules[(source_ext, target_ext)] = ConversionRule(
                source_ext=source_ext,
                target_ext=target_ext,
                handler=_image_handler(target_ext),
                label=f"{source_ext} to {target_ext}",
            )

    for source_ext in TEXT_LIKE_EXTENSIONS:
        rules[(source_ext, ".pdf")] = ConversionRule(
            source_ext=source_ext,
            target_ext=".pdf",
            handler=convert_txt_to_pdf,
            label=f"{source_ext} to PDF",
        )

    for source_ext in TEXT_LIKE_EXTENSIONS:
        for target_ext in TEXT_LIKE_EXTENSIONS:
            if source_ext == target_ext:
                continue
            rules[(source_ext, target_ext)] = ConversionRule(
                source_ext=source_ext,
                target_ext=target_ext,
                handler=_copy_text_file,
                label=f"{source_ext} to {target_ext}",
            )

    rules[(".pdf", ".txt")] = ConversionRule(
        source_ext=".pdf",
        target_ext=".txt",
        handler=convert_pdf_to_txt,
        label="PDF to text",
    )

    return rules


CONVERSION_RULES = _build_rules()
SUPPORTED_INPUT_EXTENSIONS = {source for source, _ in CONVERSION_RULES}
SUPPORTED_OUTPUT_EXTENSIONS = {target for _, target in CONVERSION_RULES}


def list_available_targets(source_ext: str) -> list[str]:
    normalized = source_ext.lower()
    targets = [target for source, target in CONVERSION_RULES if source == normalized]
    return sorted(set(targets))


def list_conversion_labels() -> list[str]:
    return sorted({rule.label for rule in CONVERSION_RULES.values()})


def run_registered_conversion(input_path: Path, output_path: Path) -> None:
    source_ext = input_path.suffix.lower()
    target_ext = output_path.suffix.lower()
    key = (source_ext, target_ext)

    rule = CONVERSION_RULES.get(key)
    if rule is None:
        raise ValueError(
            f"Unsupported conversion: {source_ext or '[no extension]'} -> {target_ext or '[no extension]'}"
        )

    rule.handler(input_path, output_path)