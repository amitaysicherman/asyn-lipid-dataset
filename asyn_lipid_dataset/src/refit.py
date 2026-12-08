#!/usr/bin/env python3
"""One-command re-fit: process every registered experiment and rebuild the calibrated model.

Chains:
  1. analyze_experiment.py   - parse each xlsx -> <key>_results.csv + solvent_factors.json
  2. build_yuval_measurements.py - merge -> yuval_measurements.csv + candidates_calibrated.{csv,md}

To add a new experiment (e.g. the anionic plate): add one entry to EXPERIMENTS in
analyze_experiment.py and, if its columns are named like exp1/exp2, extend the merge in
build_yuval_measurements.py (load() call). Then run `python3 src/refit.py`.
"""
import subprocess
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def run(mod):
    print(f"\n=== {mod} ===")
    subprocess.run([sys.executable, os.path.join(HERE, mod)], check=True)


if __name__ == "__main__":
    run("analyze_experiment.py")
    run("build_yuval_measurements.py")
    print("\nRe-fit complete. See outputs/candidates_calibrated.md and docs/solvent_effect.md.")
