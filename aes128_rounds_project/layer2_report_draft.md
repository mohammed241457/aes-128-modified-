# Layer 2 Draft: AES-128 Enhancement Report

Name A: ____________________  
Name B: ____________________  
Course: Cryptography Project  
Algorithm: AES-128  
Enhancement: Increase round count from 10 to 14  
Date: ____________________

## 1. Introduction

This Layer 2 report evaluates a structural modification to AES-128. The standard AES-128 algorithm uses 10 rounds. In this project, the chosen enhancement is to increase the round count to 14 rounds. This matches the project guideline for AES-128, which explicitly allows adding or removing rounds and measuring the avalanche effect.

The purpose of this change is to study whether extra rounds improve diffusion and how much performance cost they introduce. In addition to the official 14-round enhancement, a 6-round version was also implemented as a comparison point. However, the main enhanced version used in the project and in the live application is the 14-round AES-128 variant.

## 2. Statement of the Change

The original implementation is standard AES-128:

- key size: 128 bits
- block size: 128 bits
- number of rounds: 10

The enhanced implementation changes only one structural parameter:

- key size: 128 bits
- block size: 128 bits
- number of rounds: 14

No change was made to the S-box, state size, key size, ShiftRows, MixColumns, or AddRoundKey logic. The purpose was to isolate the effect of round count alone.

### 2.1 Reason for Choosing This Change

Rounds are directly related to how thoroughly plaintext differences spread through the ciphertext. My expectation before testing was:

- a 14-round version should have equal or slightly stronger diffusion than standard 10-round AES
- a 14-round version should be slower because it performs four extra rounds of computation

This made round-count modification a good enhancement to study because it creates a clear security-versus-performance trade-off.

## 3. Original and Modified Implementations

The project includes:

- `cipher.py`: standard AES-128 with 10 rounds
- `enhanced.py`: modified AES with support for 6 or 14 rounds
- `aes_core.py`: shared AES transformations and key expansion

The standard implementation calls the shared block cipher with `rounds = 10`, while the enhanced implementation calls it with `rounds = 14` by default. The modified version preserves the same encrypt/decrypt interface, so the live application can switch to the enhanced version without changing the rest of the program.

### 3.1 Code-Level Difference

Conceptually, the change is:

```text
Original AES-128:
Initial AddRoundKey
9 full rounds
1 final round

Enhanced AES-128:
Initial AddRoundKey
13 full rounds
1 final round
```

This means the enhanced version repeats the same secure round structure more times, causing plaintext influence to be remixed across the state for four additional rounds.

## 4. Test Methodology

The guidelines require two measurements:

1. Avalanche effect
2. Encryption speed

These were implemented in `tests.py`.

### 4.1 Avalanche Effect Test

The avalanche test was performed as follows:

1. Generate a random 128-bit key.
2. Generate a random 128-bit plaintext block.
3. Encrypt the plaintext.
4. Flip exactly one bit in the plaintext.
5. Encrypt the modified plaintext using the same key.
6. Count how many ciphertext bits changed.
7. Repeat this process 100 times.
8. Compute the mean and distribution of changed bits.

For a strong 128-bit block cipher, the expected result is that about half of the ciphertext bits change on average, which is around 64 bits.

### 4.2 Speed Benchmark

The speed benchmark was performed by encrypting the same 128-bit message 10,000 times for each variant:

- AES-128 with 10 rounds
- AES-128 with 6 rounds
- AES-128 with 14 rounds

Timing was measured using Python's `time.perf_counter()` function. The benchmark used the same key and plaintext for all three cases so the comparison would reflect the round-count change rather than input randomness.

## 5. Results

### 5.1 Avalanche Effect Results

The measured avalanche results were:

| Variant | Mean changed bits | Minimum | Maximum | Standard deviation |
|---|---:|---:|---:|---:|
| AES-128 (10 rounds) | 63.23 | 50 | 78 | 5.38 |
| AES-128 (6 rounds) | 64.25 | 52 | 81 | 5.76 |
| AES-128 (14 rounds) | 63.20 | 49 | 76 | 5.77 |

These results show that all three variants produced strong avalanche behavior, because each mean is close to the ideal 64-bit value. The detailed trial distribution is saved in `results/avalanche_samples.csv`, and the summary is saved in `results/avalanche_summary.txt`.

### 5.2 Speed Benchmark Results

The measured benchmark results were:

| Variant | Time for 10,000 encryptions |
|---|---:|
| AES-128 (10 rounds) | 1.936241 s |
| AES-128 (6 rounds) | 1.098248 s |
| AES-128 (14 rounds) | 2.769559 s |

The benchmark summary is saved in `results/benchmark_summary.txt`.

## 6. Analysis of the Results

### 6.1 Diffusion and Avalanche

The main question was whether adding four extra rounds would improve the avalanche effect. The measured mean for 14-round AES was 63.20 changed bits, while the standard 10-round AES mean was 63.23 changed bits. These values are almost identical.

This means that, in this experiment, increasing the round count from 10 to 14 did not produce a meaningful improvement in the average avalanche effect. Standard AES-128 already reaches near-ideal diffusion, so the extra rounds did not significantly raise the mean.

The 6-round variant also produced a mean close to 64 bits. This does not prove that 6-round AES is equally secure. Avalanche effect is only one metric. A reduced-round cipher may still be more vulnerable to cryptanalysis even if a simple bit-flip test looks strong.

### 6.2 Performance Cost

The performance change was much clearer than the diffusion change.

Compared with standard 10-round AES:

- the 6-round version was faster
- the 14-round version was slower

The 14-round version required about:

\[
\frac{2.769559}{1.936241} \approx 1.43
\]

times the runtime of standard AES-128 in this benchmark. This is expected because the modified version performs four additional rounds of SubBytes, ShiftRows, MixColumns, and AddRoundKey.

## 7. Conclusion

The selected enhancement for AES-128 was to increase the round count from 10 to 14 rounds. This was a valid structural modification under the project guideline and was implemented successfully in Python.

The experimental results show that:

- the 14-round version maintained strong avalanche behavior
- the average avalanche effect did not improve in a meaningful way compared with standard 10-round AES
- the 14-round version caused a clear performance cost

Therefore, the enhancement did not provide a measurable avalanche improvement in this experiment, but it did reduce performance. Based on these results, the modification increased computational cost more than it improved the tested diffusion metric.

This is an important cryptographic lesson: adding rounds can increase the security margin in theory, but practical evaluation must consider both security metrics and performance trade-offs.

## 8. Files Included

The Layer 2 deliverable is supported by the following project files:

- `cipher.py`: original AES-128 implementation
- `enhanced.py`: modified AES-128 implementation with 14-round default
- `tests.py`: avalanche, benchmark, known-answer, and round-trip tests
- `results/avalanche_summary.txt`: saved avalanche summary
- `results/avalanche_samples.csv`: raw avalanche distribution data
- `results/benchmark_summary.txt`: saved benchmark timings

## References

[1] National Institute of Standards and Technology, *Advanced Encryption Standard (AES)*, FIPS PUB 197, Nov. 26, 2001, updated May 9, 2023. [Online]. Available: https://doi.org/10.6028/NIST.FIPS.197-upd1

[2] J. Daemen and V. Rijmen, *The Design of Rijndael: AES - The Advanced Encryption Standard*. Berlin, Germany: Springer, 2002.

[3] C. Paar and J. Pelzl, *Understanding Cryptography: A Textbook for Students and Practitioners*. Berlin, Germany: Springer, 2010.

[4] D. Boneh and V. Shoup, *A Graduate Course in Applied Cryptography*, version 0.6, 2023. [Online]. Available: https://toc.cryptobook.us

[5] J. Katz and Y. Lindell, *Introduction to Modern Cryptography*, 3rd ed. Boca Raton, FL, USA: CRC Press, 2020.
