# AES-128 Round Modification Project

This project implements AES-128 from scratch in Python and studies how changing the round count affects avalanche effect and encryption speed.

## Setup

- Python version: `3.10+`
- Core cipher dependencies: standard library only
- Allowed modules used: `hashlib`, `secrets`, `time`, `csv`, `argparse`, `pathlib`, `tkinter`

## Project structure

- `aes_core.py`: shared AES transformations, key schedule, and block operations
- `cipher.py`: standard AES-128 with 10 rounds
- `enhanced.py`: modified AES variants with 6 or 14 rounds
- `tests.py`: known-answer test, round-trip test, avalanche test, and speed benchmark
- `app/file_tool.py`: command-line file encryption using the enhanced 14-round variant
- `app/photo_tool.py`: command-line photo encryption using the enhanced 14-round variant
- `app/gui_app.py`: desktop GUI application for files and photos
- `demo_photo.ppm`: sample image you can use in the live demo
- `launch_live_app.bat`: one-click launcher for the desktop app
- `layer1_report_draft.md` / `layer1_report_draft.pdf`: Layer 1 report draft
- `layer2_report_draft.md` / `layer2_report_draft.pdf`: Layer 2 report draft
- `results/`: saved avalanche and benchmark outputs for the report
- `submission_checklist.md`: guideline-to-file checklist

## Enhancement choice

The main enhanced version in this repository is the **14-round AES-128 variant**. This is a clean `+4 rounds` modification that matches the project brief. The 6-round version is also included so you can compare both reduced and increased round counts in your analysis.

Suggested report claim:

`I selected the 14-round variant as my official enhancement because extra rounds should increase diffusion, although they are expected to reduce speed. I also implemented a 6-round version as a comparison point to show what happens when rounds are removed.`

## How to run the tests

From the project folder:

```bash
py tests.py
```

Expected output:

- The known-answer test passes for standard AES-128.
- The round-trip test passes for the 10-round, 6-round, and 14-round variants.
- Avalanche effect statistics are printed for 100 trials.
- Encryption speed is printed for 10,000 encryptions per variant.
- Report-ready files are written to `results/`.

Expected saved files after running tests:

- `results/avalanche_summary.txt`
- `results/avalanche_samples.csv`
- `results/benchmark_summary.txt`

## Desktop live application

Launch the GUI app:

```bash
launch_live_app.bat
```

or

```bash
py -m app.gui_app
```

Inside the GUI:

- choose `Photo demo` or `General file demo`
- browse for the input file
- enter a password
- click `Encrypt` or `Decrypt`
- read the status panel for the output path and SHA-256 result

The GUI uses the enhanced 14-round AES implementation underneath.

## Command-line live applications

Encrypt a file:

```bash
py -m app.file_tool encrypt plain.txt plain.enc --password mysecret
```

Decrypt it again:

```bash
py -m app.file_tool decrypt plain.enc restored.txt --password mysecret
```

To verify round-trip integrity, compare the SHA-256 hashes of `plain.txt` and `restored.txt`.

## Photo encryption demo

Encrypt the sample photo:

```bash
py -m app.photo_tool encrypt demo_photo.ppm --password mysecret
```

Decrypt it again and verify it matches the original:

```bash
py -m app.photo_tool decrypt demo_photo.ppm.imgenc --password mysecret --original demo_photo.ppm
```

Expected output:

- the encrypted image payload is created as `demo_photo.ppm.imgenc`
- a metadata sidecar is created as `demo_photo.ppm.imgenc.meta`
- the decrypted image is restored as `demo_photo_restored.ppm`
- the final `Matches original: True` line confirms round-trip integrity

## Report guidance

### Layer 1 ideas

- Explain AES as a substitution-permutation network.
- Define `SubBytes`, `ShiftRows`, `MixColumns`, and `AddRoundKey`.
- Show how the 128-bit key expands into round keys.
- Use the standard AES-128 test vector in `tests.py` as a correctness check.
- Compare AES-128 with DES / 3DES as required by your pair row.

### Layer 2 ideas

- Original version: 10 rounds
- Modified version: 14 rounds
- Optional comparison version: 6 rounds
- Avalanche metric: number of ciphertext bits changed after flipping one plaintext bit
- Speed metric: total time for 10,000 encryptions of a 128-bit block

### Layer 3 demo idea

Use the GUI app during the live demo:

1. Show `demo_photo.ppm` or another small image.
2. Launch `launch_live_app.bat`.
3. In the GUI, choose `Photo demo`, browse to the image, and click `Encrypt`.
4. Show the `.imgenc` file is unreadable ciphertext.
5. Click `Decrypt` and show the restored image plus the matching SHA-256 result.

## Notes on academic integrity

The cipher logic here is written directly in Python and does not use `pycryptodome`, `cryptography`, or any other external crypto library for the AES rounds.
