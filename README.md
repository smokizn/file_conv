# File Converter (Local-Only)

Cross-platform file converter for Windows and Linux.

Now includes a desktop UI with:

- File picker
- Drag and drop input
- Clipboard paste/copy helpers

## Supported Conversions

Image formats:

- `.jpg/.jpeg/.png/.bmp/.webp/.tiff -> .pdf`
- image-to-image conversions across `.jpg/.jpeg/.png/.bmp/.webp/.tiff`

Text-like formats:

- `.txt/.md/.csv/.log -> .pdf`
- conversions between `.txt/.md/.csv/.log`

PDF:

- `.pdf -> .txt` (text extraction)

## Setup

```bash
pip install -r requirements.txt
```

Optional (recommended) install as CLI command:

```bash
pip install -e .
```

## Usage

```bash
python main.py <input_file> <output_file>
```

List all available conversion pairs:

```bash
python main.py --list-conversions
```

Example:

```bash
python main.py sample.txt output/sample.pdf
python main.py image.jpg output/image.pdf
python main.py photo.jpg output/photo.png
python main.py report.pdf output/report.txt
```

If installed with `pip install -e .`, use:

```bash
fc sample.txt output/sample.pdf
fc image.jpg output/image.pdf
fc image.webp output/image.jpg
fc report.pdf output/report.txt
```

## GUI Usage

Launch UI:

```bash
python main.py --gui
```

You can also launch UI by running without arguments:

```bash
python main.py
```

GUI features:

- Select input/output files with `Browse`
- Choose target extension from `Convert To`
- Drag one file onto the drop zone
- `Paste Input Path` from text clipboard
- `Paste From Clipboard` for copied file path or image
- `Copy Output Path` to clipboard
- `Use Suggested Output` to reset output filename/extension

## Suggested Test Cases

- Empty text file to PDF
- Large image to PDF
- Invalid input path
- Unsupported source extension (for example `.zip`)
- Unsupported conversion pair (for example `.pdf -> .png`)
- Image conversion (for example `.jpg -> .png`)
- PDF text extraction (`.pdf -> .txt`)

## Project Structure

```text
file-converter/
|-- main.py
|-- converters/
|   |-- __init__.py
|   |-- txt_to_pdf.py
|   |-- img_to_pdf.py
|-- utils/
|   |-- __init__.py
|   |-- file_handler.py
|   |-- validator.py
|-- output/
|   |-- .gitkeep
```
