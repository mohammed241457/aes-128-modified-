"""Tkinter desktop application for AES-128 file and photo encryption."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.file_tool import decrypt_file, encrypt_file
from app.photo_tool import (
    ENCRYPTED_EXTENSION,
    decrypt_photo,
    encrypt_photo,
    extension_sidecar,
    read_extension_sidecar,
)

APP_TITLE = "AES-128 Live Encryption App"
WINDOW_SIZE = "860x610"


def sha256_digest(path: Path) -> str:
    """Return the SHA-256 digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


class EncryptionApp:
    """Desktop application wrapper around the enhanced AES project tools."""

    def __init__(self, root: tk.Tk) -> None:
        """Build the full desktop interface."""
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(760, 560)
        self.root.configure(bg="#f2efe6")

        self.mode_var = tk.StringVar(value="photo")
        self.password_visible = tk.BooleanVar(value=False)
        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.original_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Choose a mode, browse for a file, and click Encrypt or Decrypt.")

        self._configure_style()
        self._build_layout()
        self._refresh_defaults()

    def _configure_style(self) -> None:
        """Configure the visual theme for the interface."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("App.TFrame", background="#f2efe6")
        style.configure("Panel.TFrame", background="#fffaf0")
        style.configure("Title.TLabel", background="#f2efe6", foreground="#1d3557", font=("Segoe UI", 20, "bold"))
        style.configure("Subtitle.TLabel", background="#f2efe6", foreground="#5c677d", font=("Segoe UI", 10))
        style.configure("Section.TLabel", background="#fffaf0", foreground="#8d0801", font=("Segoe UI", 11, "bold"))
        style.configure("Body.TLabel", background="#fffaf0", foreground="#1f2933", font=("Segoe UI", 10))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton", background=[("active", "#c8d5b9")])

    def _build_layout(self) -> None:
        """Create the main user interface."""
        outer = ttk.Frame(self.root, style="App.TFrame", padding=18)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer, style="App.TFrame")
        header.pack(fill="x", pady=(0, 14))

        ttk.Label(header, text=APP_TITLE, style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="14-round AES-128 desktop demo for files and photos",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        top_panel = ttk.Frame(outer, style="Panel.TFrame", padding=16)
        top_panel.pack(fill="x")

        ttk.Label(top_panel, text="Mode", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        mode_row = ttk.Frame(top_panel, style="Panel.TFrame")
        mode_row.grid(row=1, column=0, columnspan=4, sticky="w", pady=(6, 12))

        ttk.Radiobutton(
            mode_row,
            text="Photo demo",
            value="photo",
            variable=self.mode_var,
            command=self._on_mode_change,
        ).pack(side="left", padx=(0, 18))
        ttk.Radiobutton(
            mode_row,
            text="General file demo",
            value="file",
            variable=self.mode_var,
            command=self._on_mode_change,
        ).pack(side="left")

        self._add_path_row(
            top_panel,
            row=2,
            label="Input file",
            variable=self.input_var,
            browse_command=self._browse_input,
        )
        self._add_path_row(
            top_panel,
            row=3,
            label="Output file",
            variable=self.output_var,
            browse_command=self._browse_output,
        )
        self._add_path_row(
            top_panel,
            row=4,
            label="Original file",
            variable=self.original_var,
            browse_command=self._browse_original,
            note="Optional for decrypt verification",
        )

        ttk.Label(top_panel, text="Password", style="Section.TLabel").grid(row=5, column=0, sticky="w", pady=(12, 0))
        password_frame = ttk.Frame(top_panel, style="Panel.TFrame")
        password_frame.grid(row=6, column=0, columnspan=4, sticky="ew", pady=(6, 0))
        password_frame.columnconfigure(0, weight=1)
        self.password_entry = ttk.Entry(password_frame, textvariable=self.password_var, show="*")
        self.password_entry.grid(row=0, column=0, sticky="ew")
        ttk.Checkbutton(
            password_frame,
            text="Show password",
            variable=self.password_visible,
            command=self._toggle_password,
        ).grid(row=0, column=1, padx=(10, 0))

        button_row = ttk.Frame(outer, style="App.TFrame")
        button_row.pack(fill="x", pady=14)
        ttk.Button(button_row, text="Encrypt", style="Accent.TButton", command=self._encrypt).pack(side="left")
        ttk.Button(button_row, text="Decrypt", command=self._decrypt).pack(side="left", padx=8)
        ttk.Button(button_row, text="Clear", command=self._clear).pack(side="left", padx=8)

        info_panel = ttk.Frame(outer, style="Panel.TFrame", padding=16)
        info_panel.pack(fill="both", expand=True)
        info_panel.columnconfigure(0, weight=1)
        info_panel.rowconfigure(1, weight=1)

        ttk.Label(info_panel, text="Status", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(info_panel, textvariable=self.status_var, style="Body.TLabel", wraplength=780).grid(
            row=1, column=0, sticky="ew", pady=(8, 14)
        )

        ttk.Label(info_panel, text="Activity Log", style="Section.TLabel").grid(row=2, column=0, sticky="w")
        self.log_widget = tk.Text(
            info_panel,
            height=16,
            wrap="word",
            font=("Consolas", 10),
            bg="#f7f4ea",
            fg="#16213e",
            relief="flat",
            padx=10,
            pady=10,
        )
        self.log_widget.grid(row=3, column=0, sticky="nsew", pady=(8, 0))
        self.log_widget.insert("end", "Application ready.\n")
        self.log_widget.configure(state="disabled")

    def _add_path_row(
        self,
        parent: ttk.Frame,
        row: int,
        label: str,
        variable: tk.StringVar,
        browse_command,
        note: str | None = None,
    ) -> None:
        """Create a labelled path entry row."""
        ttk.Label(parent, text=label, style="Section.TLabel").grid(row=row * 2 - 1, column=0, sticky="w", pady=(12, 0))
        if note:
            ttk.Label(parent, text=note, style="Body.TLabel").grid(row=row * 2 - 1, column=1, columnspan=3, sticky="w")

        frame = ttk.Frame(parent, style="Panel.TFrame")
        frame.grid(row=row * 2, column=0, columnspan=4, sticky="ew", pady=(6, 0))
        frame.columnconfigure(0, weight=1)
        ttk.Entry(frame, textvariable=variable).grid(row=0, column=0, sticky="ew")
        ttk.Button(frame, text="Browse", command=browse_command).grid(row=0, column=1, padx=(10, 0))

        parent.columnconfigure(0, weight=1)

    def _toggle_password(self) -> None:
        """Toggle whether the password entry masks the password."""
        self.password_entry.configure(show="" if self.password_visible.get() else "*")

    def _clear(self) -> None:
        """Reset user-editable fields."""
        self.input_var.set("")
        self.output_var.set("")
        self.original_var.set("")
        self.password_var.set("")
        self.status_var.set("Fields cleared. Choose a new file to continue.")
        self._append_log("Cleared the current form values.")

    def _on_mode_change(self) -> None:
        """Reset stale file paths when switching between photo and general file mode."""
        self.output_var.set("")
        if self.mode_var.get() == "file":
            self.original_var.set("")
        self._refresh_defaults()

    def _browse_input(self) -> None:
        """Prompt for an input file and update the output suggestion."""
        selected = filedialog.askopenfilename(
            title="Select a source file",
            filetypes=self._filetypes_for_mode(),
        )
        if selected:
            self.input_var.set(selected)
            self.output_var.set("")
            self._refresh_defaults()

    def _browse_output(self) -> None:
        """Prompt for a custom output file."""
        suggested = self.output_var.get() or self._suggest_output_path(encrypting=True)
        selected = filedialog.asksaveasfilename(title="Select an output file", initialfile=Path(suggested).name if suggested else "")
        if selected:
            self.output_var.set(selected)

    def _browse_original(self) -> None:
        """Prompt for an original file used in hash verification."""
        selected = filedialog.askopenfilename(title="Select the original file", filetypes=self._filetypes_for_mode())
        if selected:
            self.original_var.set(selected)

    def _filetypes_for_mode(self) -> list[tuple[str, str]]:
        """Return browse dialog file filters for the selected mode."""
        if self.mode_var.get() == "photo":
            return [
                ("Images", "*.png *.jpg *.jpeg *.bmp *.gif *.ppm *.tif *.tiff *.webp"),
                ("Encrypted image payload", f"*{ENCRYPTED_EXTENSION}"),
                ("All files", "*.*"),
            ]
        return [("All files", "*.*")]

    def _refresh_defaults(self) -> None:
        """Refresh the suggested output path when the mode or input changes."""
        if self.input_var.get() and not self.output_var.get():
            suggested = self._suggest_output_path(encrypting=True)
            if suggested:
                self.output_var.set(suggested)

    def _suggest_output_path(self, encrypting: bool) -> str:
        """Suggest an output path based on the selected mode and input path."""
        if not self.input_var.get():
            return ""

        input_path = Path(self.input_var.get())
        if encrypting:
            if self.mode_var.get() == "photo":
                return str(input_path.with_suffix(input_path.suffix + ENCRYPTED_EXTENSION))
            return str(input_path.with_suffix(input_path.suffix + ".enc"))

        if self.mode_var.get() == "photo":
            if input_path.suffix == ENCRYPTED_EXTENSION:
                base = input_path.with_suffix("")
                original_extension = read_extension_sidecar(input_path)
                return str(base.with_name(base.stem + "_restored" + original_extension))
            return str(input_path.with_name(input_path.stem + "_restored"))

        if input_path.suffix == ".enc":
            base = input_path.with_suffix("")
            return str(base.with_name(base.stem + "_restored" + base.suffix))
        return str(input_path.with_name(input_path.stem + "_restored" + input_path.suffix))

    def _validate_common(self) -> tuple[Path, str]:
        """Validate the shared input fields before encryption or decryption."""
        input_text = self.input_var.get().strip()
        password = self.password_var.get()

        if not input_text:
            raise ValueError("Choose an input file first.")
        if not password:
            raise ValueError("Enter a password first.")

        input_path = Path(input_text)
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        return input_path, password

    def _prepare_after_encrypt(self, original_input: Path, result_path: Path) -> None:
        """Switch the form into a ready-to-decrypt state after encryption."""
        self.input_var.set(str(result_path))
        self.output_var.set(str(result_path.with_suffix("").with_name(original_input.stem + "_restored" + original_input.suffix)))
        if self.mode_var.get() == "photo":
            self.original_var.set(str(original_input))

    def _encrypt(self) -> None:
        """Encrypt the selected input file."""
        try:
            input_path, password = self._validate_common()
            output_path = Path(self.output_var.get().strip()) if self.output_var.get().strip() else None

            if self.mode_var.get() == "photo":
                result_path = encrypt_photo(input_path, output_path, password)
                sidecar = extension_sidecar(result_path)
                status = (
                    f"Encrypted photo successfully.\n"
                    f"Output: {result_path}\n"
                    f"SHA-256: {sha256_digest(input_path)}\n"
                    f"Metadata: {sidecar.name}"
                )
            else:
                result_path = output_path or input_path.with_suffix(input_path.suffix + ".enc")
                encrypt_file(input_path, result_path, password)
                status = (
                    f"Encrypted file successfully.\n"
                    f"Output: {result_path}\n"
                    f"SHA-256: {sha256_digest(input_path)}"
                )

            self._prepare_after_encrypt(input_path, result_path)
            self.status_var.set(status)
            self._append_log(status)
        except Exception as error:
            self._handle_error("Encryption failed", error)

    def _decrypt(self) -> None:
        """Decrypt the selected input file."""
        try:
            input_path, password = self._validate_common()
            output_path_text = self.output_var.get().strip()
            output_path = Path(output_path_text) if output_path_text else None
            if output_path is not None and output_path == input_path:
                output_path = None

            if self.mode_var.get() == "photo":
                result_path = decrypt_photo(input_path, output_path, password)
                lines = [
                    "Decrypted photo successfully.",
                    f"Output: {result_path}",
                    f"Restored SHA-256: {sha256_digest(result_path)}",
                ]
                original_text = self.original_var.get().strip()
                if original_text:
                    original_path = Path(original_text)
                    lines.append(f"Matches original: {sha256_digest(original_path) == sha256_digest(result_path)}")
            else:
                result_path = output_path or Path(self._suggest_output_path(encrypting=False))
                decrypt_file(input_path, result_path, password)
                lines = [
                    "Decrypted file successfully.",
                    f"Output: {result_path}",
                    f"Restored SHA-256: {sha256_digest(result_path)}",
                ]

            self.input_var.set(str(result_path))
            self.output_var.set("")
            status = "\n".join(lines)
            self.status_var.set(status)
            self._append_log(status)
        except Exception as error:
            self._handle_error("Decryption failed", error)

    def _handle_error(self, title: str, error: Exception) -> None:
        """Display a user-friendly error and log it."""
        message = str(error)
        self.status_var.set(message)
        self._append_log(f"{title}: {message}")
        messagebox.showerror(title, message)

    def _append_log(self, message: str) -> None:
        """Append a timestamp-free activity message to the log panel."""
        self.log_widget.configure(state="normal")
        self.log_widget.insert("end", message + "\n\n")
        self.log_widget.see("end")
        self.log_widget.configure(state="disabled")


def main() -> None:
    """Launch the AES-128 desktop application."""
    root = tk.Tk()
    EncryptionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
