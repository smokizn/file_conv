from __future__ import annotations

import re
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import ImageGrab

from converters.registry import SUPPORTED_INPUT_EXTENSIONS, list_available_targets
from main import run_conversion


def _supports_drag_and_drop() -> bool:
    try:
        import tkinterdnd2  # noqa: F401

        return True
    except Exception:
        return False


def launch_gui() -> None:
    if _supports_drag_and_drop():
        from tkinterdnd2 import DND_FILES, TkinterDnD

        root = TkinterDnD.Tk()
        app = FileConverterApp(root, dnd_files_token=DND_FILES)
    else:
        root = tk.Tk()
        app = FileConverterApp(root, dnd_files_token=None)

    app.setup_ui()
    root.mainloop()


class FileConverterApp:
    def __init__(self, root: tk.Tk, dnd_files_token: str | None) -> None:
        self.root = root
        self.dnd_files_token = dnd_files_token
        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.target_var = tk.StringVar(value=".pdf")
        self.status_var = tk.StringVar(value="Ready")

    def setup_ui(self) -> None:
        self.root.title("File Converter")
        self.root.geometry("760x420")
        self.root.minsize(620, 360)

        container = ttk.Frame(self.root, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(
            container,
            text="Private Local File Converter",
            font=("Segoe UI", 13, "bold"),
        )
        title.pack(anchor="w", pady=(0, 10))

        subtitle = ttk.Label(
            container,
            text="Convert files locally (no upload): image <-> image, text -> pdf, pdf -> text, and more.",
        )
        subtitle.pack(anchor="w", pady=(0, 10))

        input_row = ttk.Frame(container)
        input_row.pack(fill=tk.X, pady=6)
        ttk.Label(input_row, text="Input File:", width=14).pack(side=tk.LEFT)
        input_entry = ttk.Entry(input_row, textvariable=self.input_var)
        input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        ttk.Button(input_row, text="Browse", command=self.pick_input_file).pack(side=tk.LEFT)

        output_row = ttk.Frame(container)
        output_row.pack(fill=tk.X, pady=6)
        ttk.Label(output_row, text="Output File:", width=14).pack(side=tk.LEFT)
        output_entry = ttk.Entry(output_row, textvariable=self.output_var)
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        ttk.Button(output_row, text="Browse", command=self.pick_output_file).pack(side=tk.LEFT)

        target_row = ttk.Frame(container)
        target_row.pack(fill=tk.X, pady=6)
        ttk.Label(target_row, text="Convert To:", width=14).pack(side=tk.LEFT)
        self.target_combo = ttk.Combobox(
            target_row,
            textvariable=self.target_var,
            state="readonly",
            width=16,
            values=[".pdf"],
        )
        self.target_combo.pack(side=tk.LEFT)
        self.target_combo.bind("<<ComboboxSelected>>", self.on_target_change)

        clipboard_row = ttk.Frame(container)
        clipboard_row.pack(fill=tk.X, pady=6)
        ttk.Button(clipboard_row, text="Paste Input Path", command=self.paste_input_path).pack(side=tk.LEFT)
        ttk.Button(clipboard_row, text="Paste From Clipboard", command=self.paste_from_clipboard).pack(side=tk.LEFT, padx=8)
        ttk.Button(clipboard_row, text="Copy Output Path", command=self.copy_output_path).pack(side=tk.LEFT)
        ttk.Button(clipboard_row, text="Use Suggested Output", command=self.reset_output_to_default).pack(side=tk.LEFT, padx=8)

        dnd_frame = ttk.LabelFrame(container, text="Drag and Drop", padding=12)
        dnd_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.drop_label = ttk.Label(
            dnd_frame,
            text=self._drop_text(),
            justify=tk.CENTER,
            anchor="center",
        )
        self.drop_label.pack(fill=tk.BOTH, expand=True)

        if self.dnd_files_token:
            self.drop_label.drop_target_register(self.dnd_files_token)
            self.drop_label.dnd_bind("<<Drop>>", self.on_drop)

        action_row = ttk.Frame(container)
        action_row.pack(fill=tk.X)
        ttk.Button(action_row, text="Convert", command=self.convert, style="Accent.TButton").pack(side=tk.LEFT)
        ttk.Label(action_row, textvariable=self.status_var).pack(side=tk.LEFT, padx=12)

        self.root.bind("<Control-v>", self.on_ctrl_v)
        self._refresh_target_options()

    def _drop_text(self) -> str:
        if self.dnd_files_token:
            return "Drop one file here to auto-fill Input (and Output if empty)."
        return (
            "Install 'tkinterdnd2' to enable drag and drop.\n"
            "You can still use Browse and clipboard buttons."
        )

    def pick_input_file(self) -> None:
        all_supported_pattern = " ".join(f"*{ext}" for ext in sorted(SUPPORTED_INPUT_EXTENSIONS))
        filetypes = [("Supported", all_supported_pattern), ("All files", "*.*")]
        selected = filedialog.askopenfilename(title="Select input file", filetypes=filetypes)
        if selected:
            self.input_var.set(selected)
            self._refresh_target_options()
            self.ensure_default_output()
            self.status_var.set("Input selected")

    def pick_output_file(self) -> None:
        target_ext = self.target_var.get().strip() or ".pdf"
        target_label = target_ext.upper().replace(".", "") or "File"
        selected = filedialog.asksaveasfilename(
            title="Select output file",
            defaultextension=target_ext,
            filetypes=[(target_label, f"*{target_ext}"), ("All files", "*.*")],
        )
        if selected:
            self.output_var.set(selected)
            self.status_var.set("Output selected")

    def paste_input_path(self) -> None:
        path = self._get_clipboard_text()
        if not path:
            return
        self.input_var.set(path)
        self._refresh_target_options()
        self.ensure_default_output()
        self.status_var.set("Pasted input path")

    def paste_from_clipboard(self) -> None:
        image = ImageGrab.grabclipboard()

        if isinstance(image, list) and image:
            candidate = Path(str(image[0]))
            if candidate.exists():
                self.input_var.set(str(candidate))
                self._refresh_target_options()
                self.ensure_default_output()
                self.status_var.set("Pasted file path from clipboard")
                return

        if hasattr(image, "save"):
            temp_path = Path.cwd() / "output" / "clipboard_image.png"
            temp_path.parent.mkdir(parents=True, exist_ok=True)
            image.save(temp_path, "PNG")
            self.input_var.set(str(temp_path))
            self._refresh_target_options()
            self.ensure_default_output(suffix="_from_clipboard")
            self.status_var.set("Pasted image from clipboard")
            return

        # Fallback to plain text clipboard path.
        path = self._get_clipboard_text()
        if path:
            self.input_var.set(path)
            self._refresh_target_options()
            self.ensure_default_output()
            self.status_var.set("Pasted text path from clipboard")
            return

        messagebox.showerror("Clipboard", "No usable file or image found in clipboard.")

    def copy_output_path(self) -> None:
        out = self.output_var.get().strip()
        if not out:
            messagebox.showerror("Output Path", "Output path is empty.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(out)
        self.status_var.set("Output path copied")

    def on_drop(self, event: tk.Event) -> None:
        dropped_files = self._parse_dnd_payload(event.data)
        if not dropped_files:
            messagebox.showerror("Drag and Drop", "No file detected in drop payload.")
            return

        first = Path(dropped_files[0])
        self.input_var.set(str(first))
        self._refresh_target_options()
        self.ensure_default_output()
        self.status_var.set("Input set from drag and drop")

    def on_ctrl_v(self, _event: tk.Event) -> None:
        self.paste_from_clipboard()

    def on_target_change(self, _event: tk.Event) -> None:
        self.ensure_default_output(force=True)
        self.status_var.set("Target format changed")

    def reset_output_to_default(self) -> None:
        self.ensure_default_output(force=True)
        self.status_var.set("Suggested output applied")

    def ensure_default_output(self, suffix: str = "", force: bool = False) -> None:
        input_path = Path(self.input_var.get().strip())
        if not input_path.name:
            return
        current_output = self.output_var.get().strip()
        if current_output and not force:
            return
        target_ext = self.target_var.get().strip() or ".pdf"
        default_output = Path.cwd() / "output" / f"{input_path.stem}{suffix}{target_ext}"
        self.output_var.set(str(default_output))

    def _refresh_target_options(self) -> None:
        input_text = self.input_var.get().strip()
        if not input_text:
            self.target_combo["values"] = [".pdf"]
            self.target_var.set(".pdf")
            return

        source_ext = Path(input_text).suffix.lower()
        options = list_available_targets(source_ext)
        if not options:
            self.target_combo["values"] = []
            self.target_var.set("")
            self.status_var.set("No conversion options for selected input")
            return

        self.target_combo["values"] = options
        current_target = self.target_var.get().strip().lower()
        if current_target not in options:
            self.target_var.set(options[0])

    def _normalize_output_extension(self) -> None:
        output_text = self.output_var.get().strip()
        target_ext = self.target_var.get().strip().lower()
        if not output_text or not target_ext:
            return

        output_path = Path(output_text)
        if output_path.suffix.lower() == target_ext:
            return

        if output_path.suffix:
            output_path = output_path.with_suffix(target_ext)
        else:
            output_path = output_path.with_name(f"{output_path.name}{target_ext}")

        self.output_var.set(str(output_path))

    def convert(self) -> None:
        input_file = self.input_var.get().strip()
        output_file = self.output_var.get().strip()

        if not input_file or not output_file:
            messagebox.showerror("Missing Fields", "Please provide input and output paths.")
            return

        self._normalize_output_extension()
        output_file = self.output_var.get().strip()

        try:
            ext = Path(input_file).suffix.lower()
            if ext not in SUPPORTED_INPUT_EXTENSIONS:
                supported = ", ".join(sorted(SUPPORTED_INPUT_EXTENSIONS))
                raise ValueError(f"Unsupported input extension '{ext}'. Supported: {supported}")

            run_conversion(input_file, output_file)
        except Exception as error:
            self.status_var.set("Conversion failed")
            messagebox.showerror("Conversion Error", str(error))
            return

        self.status_var.set("Conversion complete")
        messagebox.showinfo("Success", f"Converted to:\n{output_file}")

    def _get_clipboard_text(self) -> str:
        try:
            value = self.root.clipboard_get().strip()
        except tk.TclError:
            return ""

        if not value:
            return ""

        value = value.strip('"')
        return value

    @staticmethod
    def _parse_dnd_payload(payload: str) -> list[str]:
        # Handles Windows/macOS brace-wrapped paths with spaces.
        brace_pattern = re.findall(r"\{([^}]*)\}", payload)
        if brace_pattern:
            return [p for p in brace_pattern if p]

        return [p for p in payload.split() if p]
