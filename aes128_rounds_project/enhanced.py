"""Modified AES-128 implementation with alternative round counts."""

from __future__ import annotations

from aes_core import BLOCK_SIZE, KEY_SIZE, decrypt_block, encrypt_block

SUPPORTED_ROUNDS = (6, 14)
ROUNDS = 14


def _validate_supported_rounds(rounds: int) -> None:
    """Ensure the enhanced implementation uses one of the project round counts."""
    if rounds not in SUPPORTED_ROUNDS:
        raise ValueError(f"Supported modified round counts are {SUPPORTED_ROUNDS}.")


def encrypt(key: bytes, plaintext: bytes) -> bytes:
    """Encrypt one 16-byte block with the default enhanced 14-round variant."""
    return encrypt_with_rounds(key, plaintext, rounds=ROUNDS)


def decrypt(key: bytes, ciphertext: bytes) -> bytes:
    """Decrypt one 16-byte block with the default enhanced 14-round variant."""
    return decrypt_with_rounds(key, ciphertext, rounds=ROUNDS)


def encrypt_with_rounds(key: bytes, plaintext: bytes, rounds: int) -> bytes:
    """Encrypt one 16-byte block using the chosen modified round count."""
    _validate_supported_rounds(rounds)
    return encrypt_block(key, plaintext, rounds=rounds)


def decrypt_with_rounds(key: bytes, ciphertext: bytes, rounds: int) -> bytes:
    """Decrypt one 16-byte block using the chosen modified round count."""
    _validate_supported_rounds(rounds)
    return decrypt_block(key, ciphertext, rounds=rounds)


__all__ = [
    "BLOCK_SIZE",
    "KEY_SIZE",
    "ROUNDS",
    "SUPPORTED_ROUNDS",
    "encrypt",
    "decrypt",
    "encrypt_with_rounds",
    "decrypt_with_rounds",
]
