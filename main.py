from __future__ import annotations

import argparse
import sys
from pathlib import Path

from converters.registry import list_conversion_labels, run_registered_conversion
from utils.file_handler import prepare_output_path
from utils.validator import validate_input_file, validate_output_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert supported files (.txt/.jpg/.jpeg/.png) to PDF."
    )
    parser.add_argument("input_file", nargs="?", help="Path to input file")
    parser.add_argument("output_file", nargs="?", help="Path to output PDF file")
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch graphical interface",
    )
    parser.add_argument(
        "--list-conversions",
        action="store_true",
        help="Print all available conversion pairs and exit",
    )
    return parser


def run_conversion(input_file: str, output_file: str) -> None:
    input_path = Path(input_file).expanduser().resolve()
    output_path = prepare_output_path(Path(output_file).expanduser().resolve())

    validate_input_file(input_path)
    validate_output_file(output_path, input_path=input_path)
    run_registered_conversion(input_path, output_path)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.list_conversions:
        for label in list_conversion_labels():
            print(label)
        return 0

    if args.gui or (args.input_file is None and args.output_file is None):
        from ui import launch_gui

        launch_gui()
        return 0

    if not args.input_file or not args.output_file:
        parser.error("input_file and output_file are required in CLI mode")

    try:
        run_conversion(args.input_file, args.output_file)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except Exception as error:  # pylint: disable=broad-except
        print(f"Conversion failed: {error}", file=sys.stderr)
        return 2

    print(f"Converted '{args.input_file}' -> '{args.output_file}'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
