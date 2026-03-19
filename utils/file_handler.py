from __future__ import annotations

from pathlib import Path


def prepare_output_path(output_path: Path) -> Path:
    """Create missing output directories and return normalized path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    return output_path
