# Lean speed test

This repository measures how fast the Lean 4 kernel does whole-number arithmetic on different machines.

- `files/`: the Lean test files. `must_fail.lean` is false on purpose.
- `run_lean.py`: checks a list of files and records the time and the peak memory of each one.
- `.github/workflows/check.yml`: does the same on GitHub Actions, on several machines at the same time.
