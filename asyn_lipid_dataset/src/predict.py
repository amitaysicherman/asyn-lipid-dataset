#!/usr/bin/env python3
"""THE MODEL, runnable. Shows the decision tree + predictions, or scores a lipid you name.

Usage:
  python3 src/predict.py                 # print the decision tree + the full ranked predictions
  python3 src/predict.py GM1             # prediction + reasoning for one lipid (measured or prior)
  python3 src/predict.py DMPC DOPS chol  # several at once

It reads the calibrated outputs (outputs/candidates_calibrated.csv, lipid_library_scored.csv),
so it always reflects the latest re-fit on Yuval's data.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "outputs")

TREE = """
THE MODEL  (decision tree, pinned to Yuval's assay: A53T, pH 7.4, high lipid:protein)
  lipid
   |- anionic head (PS/PG/PA/ganglioside)
   |    |- ganglioside (big sugar head)      -> REDUCE  (strongest; GM1 validated)
   |    |- single-chain (fatty acid/lyso)    -> PROMOTE (detergent micelle)
   |    '- bilayer-former (DOPS/POPG/CL)      -> REDUCE  (prior; being tested)
   |- sterol (cholesterol)                    -> PROMOTE at high %   (measured)
   '- zwitterionic (PC/PE/SM)
        |- fluid & short saturated (DMPC)     -> mild reduce
        '- gel/long (DPPC/DSPC)               -> PROMOTE / non-protective  (measured)
Modifiers fixed by the assay: neutral pH + high ratio -> binders reduce; more solvent -> less fibril.
"""


def load(fn):
    p = os.path.join(OUT, fn)
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []


def main():
    cal = {r["lipid"].lower(): r for r in load("candidates_calibrated.csv")}
    lib = {r["lipid"].lower(): r for r in load("lipid_library_scored.csv")}
    alias = {"chol": "cholesterol", "cholesterol": "cholesterol", "sm": "sm(16:0)"}
    args = [a for a in sys.argv[1:]]
    if not args:
        print(TREE)
        print("RANKED PREDICTIONS (measured anchors first, then literature prior):\n")
        rows = load("candidates_calibrated.csv")[:25]
        print(f"  {'#':>2}  {'lipid':24} {'source':9} {'effect':16} score")
        for i, r in enumerate(rows, 1):
            print(f"  {i:>2}. {r['lipid']:24} {r['source']:9} {r['effect']:16} {r['cal_score']}")
        print("\nFull list: outputs/candidates_calibrated.csv (all lipids) | "
              "liposomes: outputs/liposome_formulations_ranked.md")
        print("Run `python3 src/predict.py <lipid>` for one lipid's prediction + reasoning.")
        return
    for a in args:
        key = alias.get(a.lower(), a.lower())
        r = cal.get(key) or lib.get(key)
        if not r:
            # try startswith (e.g. 'sm' -> 'SM(16:0)')
            hit = next((v for k, v in {**lib, **cal}.items() if k.startswith(a.lower())), None)
            r = hit
        if not r:
            print(f"\n{a}: not in the library. The model scores it from its features — tell me its "
                  f"headgroup/charge/chains and I'll add it.")
            continue
        src = r.get("source", "prior")
        effect = r.get("effect") or r.get("predicted")
        why = r.get("rationale", "")
        tag = "MEASURED (Yuval's data)" if src == "MEASURED" else "PREDICTED (literature prior)"
        print(f"\n{r['lipid']}:  {effect}   [{tag}]")
        if why:
            print(f"   reason: {why}")


if __name__ == "__main__":
    main()
