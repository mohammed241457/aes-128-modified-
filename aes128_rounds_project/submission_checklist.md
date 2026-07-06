# Submission Checklist

This checklist maps the project guideline to the files currently in this folder.

## Layer 1: Mathematical analysis report

- `Done`: draft report written in `layer1_report_draft.md`
- `Done`: PDF export created in `layer1_report_draft.pdf`
- `Done`: AES history and motivation included
- `Done`: mathematical foundations included
- `Done`: key schedule explanation included
- `Done`: round-by-round encryption example included
- `Done`: decryption explanation included
- `Done`: security analysis included
- `Done`: comparison table with DES / 3DES included
- `Done`: 5+ references included in IEEE-style numbering
- `Manual`: replace placeholder names and date
- `Manual`: final proofreading and formatting polish if you want a nicer-looking PDF

## Layer 2: Enhancement report

- `Done`: standard AES-128 implementation in `cipher.py`
- `Done`: enhanced 14-round AES-128 implementation in `enhanced.py`
- `Done`: optional 6-round comparison implementation in `enhanced.py`
- `Done`: Layer 2 report draft in `layer2_report_draft.md`
- `Done`: Layer 2 PDF export in `layer2_report_draft.pdf`
- `Done`: 100-trial avalanche test in `tests.py`
- `Done`: 10,000-encryption benchmark in `tests.py`
- `Done`: avalanche summary saved in `results/avalanche_summary.txt`
- `Done`: avalanche distribution saved in `results/avalanche_samples.csv`
- `Done`: benchmark summary saved in `results/benchmark_summary.txt`
- `Manual`: replace placeholder names and date

## Layer 3: Live application

- `Done`: live Python application in `app/file_tool.py`
- `Done`: photo-encryption live application in `app/photo_tool.py`
- `Done`: desktop GUI live application in `app/gui_app.py`
- `Done`: application uses the enhanced 14-round implementation
- `Done`: file encryption and decryption demo works
- `Done`: photo encryption and decryption demo works
- `Done`: one-click launcher included as `launch_live_app.bat`
- `Done`: sample photo file included as `demo_photo.ppm`
- `Done`: README includes usage instructions
- `Manual`: create or publish the GitHub repository link if your class requires submission by repo

## Code quality requirements

- `Done`: encrypt/decrypt interface in `cipher.py`
- `Done`: matching enhanced interface in `enhanced.py`
- `Done`: known-answer test in `tests.py`
- `Done`: round-trip test in `tests.py`
- `Done`: avalanche test in `tests.py`
- `Done`: constants named instead of hidden magic numbers
- `Done`: function docstrings included
- `Done`: README explains how to run tests and app

## Extra notes

- `Check`: if your actual working folder is `E:\intro to crypto project\aes128_rounds_project`, copy these updated files there too.
- `Check`: sample demo files currently in the folder are optional and can be kept for presentation practice.
