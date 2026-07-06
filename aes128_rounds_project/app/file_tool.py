"""Simple file-encryption demo that uses the enhanced 14-round AES variant."""

from __future__ import annotations

import argparse
import hashlib
import secrets
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[1]))

import enhanced

BLOCK_SIZE = 16
FILE_MAGIC = b"A14F1"


def derive_key(password: str) -> bytes:
    """Derive a 16-byte AES-128 key from a user password."""
    digest = hashlib.sha256(password.encode("utf-8")).digest()
    return digest[:BLOCK_SIZE]


def xor_bytes(left: bytes, right: bytes) -> bytes:
    """XOR two equal-length byte strings."""
    return bytes(first ^ second for first, second in zip(left, right))


def pkcs7_pad(data: bytes) -> bytes:
    """Apply PKCS#7 padding so the data length becomes a multiple of 16."""
    padding_length = BLOCK_SIZE - (len(data) % BLOCK_SIZE)
    return data + bytes([padding_length] * padding_length)


def pkcs7_unpad(data: bytes) -> bytes:
    """Remove PKCS#7 padding and reject malformed input."""
    if not data or len(data) % BLOCK_SIZE != 0:
        raise ValueError("Padded data must be non-empty and aligned to 16 bytes.")
    padding_length = data[-1]
    if padding_length < 1 or padding_length > BLOCK_SIZE:
        raise ValueError("Invalid PKCS#7 padding length.")
    if data[-padding_length:] != bytes([padding_length] * padding_length):
        raise ValueError("Invalid PKCS#7 padding bytes.")
    return data[:-padding_length]


def cbc_encrypt(key: bytes, plaintext: bytes, iv: bytes) -> bytes:
    """Encrypt arbitrary-length plaintext with CBC mode built from the block cipher."""
    padded = pkcs7_pad(plaintext)
    previous = iv
    ciphertext_blocks: list[bytes] = []
    for index in range(0, len(padded), BLOCK_SIZE):
        block = padded[index:index + BLOCK_SIZE]
        encrypted = enhanced.encrypt(key, xor_bytes(block, previous))
        ciphertext_blocks.append(encrypted)
        previous = encrypted
    return b"".join(ciphertext_blocks)


def cbc_decrypt(key: bytes, ciphertext: bytes, iv: bytes) -> bytes:
    """Decrypt arbitrary-length ciphertext with CBC mode built from the block cipher."""
    if not ciphertext or len(ciphertext) % BLOCK_SIZE != 0:
        raise ValueError("Ciphertext must be non-empty and aligned to 16 bytes.")
    previous = iv
    plaintext_blocks: list[bytes] = []
    for index in range(0, len(ciphertext), BLOCK_SIZE):
        block = ciphertext[index:index + BLOCK_SIZE]
        decrypted = enhanced.decrypt(key, block)
        plaintext_blocks.append(xor_bytes(decrypted, previous))
        previous = block
    return pkcs7_unpad(b"".join(plaintext_blocks))


def encrypt_file(input_path: Path, output_path: Path, password: str) -> None:
    """Encrypt a file and write a compact header plus ciphertext."""
    key = derive_key(password)
    iv = secrets.token_bytes(BLOCK_SIZE)
    plaintext = input_path.read_bytes()
    ciphertext = cbc_encrypt(key, plaintext, iv)
    output_path.write_bytes(FILE_MAGIC + iv + ciphertext)


def decrypt_file(input_path: Path, output_path: Path, password: str) -> None:
    """Decrypt a file produced by this tool and restore the original bytes."""
    key = derive_key(password)
    payload = input_path.read_bytes()
    if len(payload) < len(FILE_MAGIC) + BLOCK_SIZE or not payload.startswith(FILE_MAGIC):
        raise ValueError("Input file does not look like an AES round-project payload.")
    iv = payload[len(FILE_MAGIC):len(FILE_MAGIC) + BLOCK_SIZE]
    ciphertext = payload[len(FILE_MAGIC) + BLOCK_SIZE:]
    plaintext = cbc_decrypt(key, ciphertext, iv)
    output_path.write_bytes(plaintext)


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser for the demo application."""
    parser = argparse.ArgumentParser(description="Encrypt or decrypt files with the 14-round AES variant.")
    parser.add_argument("mode", choices=("encrypt", "decrypt"), help="Choose whether to encrypt or decrypt.")
    parser.add_argument("input_path", type=Path, help="Path to the source file.")
    parser.add_argument("output_path", type=Path, help="Path to the destination file.")
    parser.add_argument("--password", required=True, help="Password used to derive the AES key.")
    return parser


def main() -> None:
    """Run the file-encryption demo from the command line."""
    parser = build_parser()
    args = parser.parse_args()

    if args.mode == "encrypt":
        encrypt_file(args.input_path, args.output_path, args.password)
        print(f"Encrypted {args.input_path} -> {args.output_path}")
    else:
        decrypt_file(args.input_path, args.output_path, args.password)
        print(f"Decrypted {args.input_path} -> {args.output_path}")


if __name__ == "__main__":
    main()
