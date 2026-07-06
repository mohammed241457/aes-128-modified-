"""Photo-specific encryption demo built on the 14-round AES variant."""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.file_tool import decrypt_file, encrypt_file

PHOTO_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".ppm", ".tif", ".tiff", ".webp"}
ENCRYPTED_EXTENSION = ".imgenc"


def sha256_digest(path: Path) -> str:
    """Return the SHA-256 digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_photo_path(path: Path) -> None:
    """Reject input files that do not look like supported photo formats."""
    if path.suffix.lower() not in PHOTO_EXTENSIONS:
        allowed = ", ".join(sorted(PHOTO_EXTENSIONS))
        raise ValueError(f"Unsupported photo type '{path.suffix}'. Supported types: {allowed}")


def default_encrypted_output(input_path: Path) -> Path:
    """Choose a default encrypted output path for a photo."""
    return input_path.with_suffix(input_path.suffix + ENCRYPTED_EXTENSION)


def default_decrypted_output(input_path: Path, original_extension: str) -> Path:
    """Choose a default decrypted output path for a photo."""
    stem = input_path.stem
    if stem.endswith(".jpg") or stem.endswith(".jpeg") or stem.endswith(".png") or stem.endswith(".bmp") or stem.endswith(".gif") or stem.endswith(".ppm") or stem.endswith(".tif") or stem.endswith(".tiff") or stem.endswith(".webp"):
        base = input_path.with_suffix("")
        return base.with_name(base.stem + "_restored" + original_extension)
    return input_path.with_name(input_path.stem + "_restored" + original_extension)


def extension_sidecar(path: Path) -> Path:
    """Return the sidecar file that stores the original photo extension."""
    return path.with_suffix(path.suffix + ".meta")


def write_extension_sidecar(encrypted_path: Path, original_extension: str) -> None:
    """Save the original file extension beside the encrypted payload."""
    extension_sidecar(encrypted_path).write_text(original_extension, encoding="utf-8")


def read_extension_sidecar(encrypted_path: Path) -> str:
    """Load the original file extension from the encrypted payload sidecar."""
    sidecar = extension_sidecar(encrypted_path)
    if not sidecar.exists():
        return ".png"
    extension = sidecar.read_text(encoding="utf-8").strip().lower()
    if extension not in PHOTO_EXTENSIONS:
        return ".png"
    return extension


def encrypt_photo(input_path: Path, output_path: Path | None, password: str) -> Path:
    """Encrypt a photo file and create an encrypted output plus metadata sidecar."""
    validate_photo_path(input_path)
    chosen_output = output_path or default_encrypted_output(input_path)
    encrypt_file(input_path, chosen_output, password)
    write_extension_sidecar(chosen_output, input_path.suffix.lower())
    return chosen_output


def decrypt_photo(input_path: Path, output_path: Path | None, password: str) -> Path:
    """Decrypt a photo file and restore it with the original extension."""
    original_extension = read_extension_sidecar(input_path)
    chosen_output = output_path or default_decrypted_output(input_path, original_extension)
    decrypt_file(input_path, chosen_output, password)
    return chosen_output


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser for the photo encryption demo."""
    parser = argparse.ArgumentParser(description="Encrypt or decrypt photo files with the 14-round AES variant.")
    parser.add_argument("mode", choices=("encrypt", "decrypt"), help="Choose whether to encrypt or decrypt.")
    parser.add_argument("input_path", type=Path, help="Path to the source image or encrypted image payload.")
    parser.add_argument("--output", type=Path, help="Optional custom output path.")
    parser.add_argument("--password", required=True, help="Password used to derive the AES key.")
    parser.add_argument(
        "--original",
        type=Path,
        help="Optional original image path to compare SHA-256 after decryption during a demo.",
    )
    return parser


def main() -> None:
    """Run the photo encryption demo from the command line."""
    parser = build_parser()
    args = parser.parse_args()

    if args.mode == "encrypt":
        output_path = encrypt_photo(args.input_path, args.output, args.password)
        print(f"Encrypted photo: {args.input_path} -> {output_path}")
        print(f"Original SHA-256:  {sha256_digest(args.input_path)}")
        print(f"Ciphertext bytes:  {output_path.stat().st_size}")
        print(f"Metadata sidecar:  {extension_sidecar(output_path).name}")
        return

    output_path = decrypt_photo(args.input_path, args.output, args.password)
    print(f"Decrypted photo: {args.input_path} -> {output_path}")
    print(f"Restored SHA-256:  {sha256_digest(output_path)}")
    if args.original:
        match = sha256_digest(args.original) == sha256_digest(output_path)
        print(f"Matches original: {match}")


if __name__ == "__main__":
    main()
