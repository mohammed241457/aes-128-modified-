"""Project tests for AES correctness, avalanche effect, and performance."""

from __future__ import annotations

import csv
import random
import statistics
import time
from dataclasses import dataclass
from pathlib import Path

import cipher
import enhanced

TRIALS = 100
BENCHMARK_RUNS = 10_000
ROUND_TRIP_CASES = 1_000
RESULTS_DIR = Path("results")


@dataclass
class AvalancheStats:
    """Store avalanche summary statistics for one implementation."""

    label: str
    mean_changed_bits: float
    min_changed_bits: int
    max_changed_bits: int
    samples: list[int]


def flip_bit(block: bytes, bit_index: int) -> bytes:
    """Return a copy of the block with one selected bit flipped."""
    mutated = bytearray(block)
    byte_index, offset = divmod(bit_index, 8)
    mutated[byte_index] ^= 1 << offset
    return bytes(mutated)


def count_changed_bits(left: bytes, right: bytes) -> int:
    """Count how many bits differ between two equal-length byte strings."""
    return sum((first ^ second).bit_count() for first, second in zip(left, right))


def known_answer_test() -> None:
    """Validate the AES-128 implementation against a standard NIST test vector."""
    key = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    plaintext = bytes.fromhex("00112233445566778899aabbccddeeff")
    expected_ciphertext = bytes.fromhex("69c4e0d86a7b0430d8cdb78070b4c55a")
    actual_ciphertext = cipher.encrypt(key, plaintext)
    assert actual_ciphertext == expected_ciphertext, (
        f"Known-answer test failed: expected {expected_ciphertext.hex()} "
        f"but got {actual_ciphertext.hex()}."
    )


def round_trip_test() -> None:
    """Ensure every implementation decrypts back to the original plaintext."""
    for _ in range(ROUND_TRIP_CASES):
        key = random.randbytes(16)
        plaintext = random.randbytes(16)

        ciphertext = cipher.encrypt(key, plaintext)
        assert cipher.decrypt(key, ciphertext) == plaintext

        for rounds in enhanced.SUPPORTED_ROUNDS:
            modified = enhanced.encrypt_with_rounds(key, plaintext, rounds)
            restored = enhanced.decrypt_with_rounds(key, modified, rounds)
            assert restored == plaintext, f"Round-trip failed for {rounds} rounds."


def measure_avalanche(label: str, encrypt_function) -> AvalancheStats:
    """Measure avalanche effect by flipping one plaintext bit over many trials."""
    samples: list[int] = []
    for _ in range(TRIALS):
        key = random.randbytes(16)
        plaintext = random.randbytes(16)
        bit_index = random.randrange(128)
        mutated_plaintext = flip_bit(plaintext, bit_index)

        baseline = encrypt_function(key, plaintext)
        mutated = encrypt_function(key, mutated_plaintext)
        samples.append(count_changed_bits(baseline, mutated))

    return AvalancheStats(
        label=label,
        mean_changed_bits=statistics.mean(samples),
        min_changed_bits=min(samples),
        max_changed_bits=max(samples),
        samples=samples,
    )


def benchmark(label: str, encrypt_function) -> float:
    """Time a fixed number of encryptions on one 128-bit message."""
    key = bytes(range(16))
    plaintext = bytes(reversed(range(16)))
    start = time.perf_counter()
    for _ in range(BENCHMARK_RUNS):
        encrypt_function(key, plaintext)
    end = time.perf_counter()
    duration = end - start
    print(f"{label:18} {duration:.6f} seconds for {BENCHMARK_RUNS} encryptions")
    return duration


def print_avalanche_summary(stats: AvalancheStats) -> None:
    """Print a concise avalanche-effect summary for the report."""
    print(
        f"{stats.label:18} mean={stats.mean_changed_bits:.2f} bits, "
        f"min={stats.min_changed_bits}, max={stats.max_changed_bits}, "
        f"stdev={statistics.pstdev(stats.samples):.2f}"
    )


def save_avalanche_results(stats_collection: list[AvalancheStats]) -> None:
    """Save avalanche samples and summary statistics for report use."""
    RESULTS_DIR.mkdir(exist_ok=True)

    summary_path = RESULTS_DIR / "avalanche_summary.txt"
    sample_path = RESULTS_DIR / "avalanche_samples.csv"

    with summary_path.open("w", encoding="utf-8") as handle:
        handle.write("Avalanche effect summary\n")
        handle.write("========================\n")
        for stats in stats_collection:
            handle.write(
                f"{stats.label}: mean={stats.mean_changed_bits:.2f}, "
                f"min={stats.min_changed_bits}, max={stats.max_changed_bits}, "
                f"stdev={statistics.pstdev(stats.samples):.2f}\n"
            )

    with sample_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["trial", "variant", "changed_bits"])
        for stats in stats_collection:
            for index, sample in enumerate(stats.samples, start=1):
                writer.writerow([index, stats.label, sample])


def save_benchmark_results(results: list[tuple[str, float]]) -> None:
    """Save benchmark timings for report use."""
    RESULTS_DIR.mkdir(exist_ok=True)
    summary_path = RESULTS_DIR / "benchmark_summary.txt"
    with summary_path.open("w", encoding="utf-8") as handle:
        handle.write("Encryption benchmark summary\n")
        handle.write("============================\n")
        for label, seconds in results:
            handle.write(f"{label}: {seconds:.6f} seconds for {BENCHMARK_RUNS} encryptions\n")


def main() -> None:
    """Run the full project test suite and print report-ready metrics."""
    random.seed(2026)
    known_answer_test()
    round_trip_test()

    print("Correctness checks passed.")
    print("\nAvalanche effect over 100 trials:")
    baseline_stats = measure_avalanche("AES-128 (10)", cipher.encrypt)
    reduced_stats = measure_avalanche(
        "AES-128 (6)", lambda key, block: enhanced.encrypt_with_rounds(key, block, 6)
    )
    increased_stats = measure_avalanche(
        "AES-128 (14)", lambda key, block: enhanced.encrypt_with_rounds(key, block, 14)
    )
    for stats in (baseline_stats, reduced_stats, increased_stats):
        print_avalanche_summary(stats)
    save_avalanche_results([baseline_stats, reduced_stats, increased_stats])

    print("\nEncryption speed benchmark:")
    benchmark_results = [
        ("AES-128 (10)", benchmark("AES-128 (10)", cipher.encrypt)),
        ("AES-128 (6)", benchmark("AES-128 (6)", lambda key, block: enhanced.encrypt_with_rounds(key, block, 6))),
        ("AES-128 (14)", benchmark("AES-128 (14)", lambda key, block: enhanced.encrypt_with_rounds(key, block, 14))),
    ]
    save_benchmark_results(benchmark_results)
    print("\nSaved report files in the results folder.")


if __name__ == "__main__":
    main()
