"""Reference AES-128 implementation using the standard 10 rounds."""

from __future__ import annotations

from aes_core import BLOCK_SIZE, KEY_SIZE, decrypt_block, encrypt_block

ROUNDS = 10


def encrypt(key: bytes, plaintext: bytes) -> bytes:
    """Encrypt one 16-byte block with standard AES-128."""
    return encrypt_block(key, plaintext, rounds=ROUNDS)


def decrypt(key: bytes, ciphertext: bytes) -> bytes:
    """Decrypt one 16-byte block with standard AES-128."""
    return decrypt_block(key, ciphertext, rounds=ROUNDS)


__all__ = ["BLOCK_SIZE", "KEY_SIZE", "ROUNDS", "encrypt", "decrypt"]
