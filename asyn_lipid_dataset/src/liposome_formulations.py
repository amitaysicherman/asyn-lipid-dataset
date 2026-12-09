#!/usr/bin/env python3
"""Predict & rank LIPOSOME formulations (base + dopants at mol%) for inhibiting a-syn fibrils.

Yuval is moving from free lipids to liposomes (toward deliverable particles). This is the model's
home turf: the source literature is almost all vesicles. Here each formulation is scored by the
same decision-tree rules applied to the MIXTURE surface composition:

  + ganglioside present (GM1/GM3)            : strongest driver  (GM1 liposomes = validated inhibitor)
  + anionic mol% (PS / PG / cardiolipin)     : surface charge -> binding -> sequestration at high ratio
  + fluid neutral base (DOPC/POPC)           : mild protective (fluid PCs sat below control in exp 2)
  - cholesterol mol%                         : promoter (measured; raises membrane hydrophobicity)
  - gel/saturated base (DPPC/DSPC)           : promoter / non-sequestering

Assumes Yuval's regime: A53T, pH 7.4, HIGH lipid:protein (so binders REDUCE). Prediction, to test.
Output: outputs/liposome_formulations_ranked.csv / .md
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "outputs")

ANIONIC = {"DOPS", "POPS", "DMPS", "POPG", "DOPG", "Cardiolipin", "DMPG"}
GANGLIOSIDE = {"GM1", "GM3", "GD1a"}
GEL_BASE = {"DPPC", "DSPC"}

# formulations: (name, {component: mol%}), should sum ~100
FORMULATIONS = [
    ("DOPC + 10% GM1",            {"DOPC": 90, "GM1": 10}),
    ("DOPC + 20% GM1",            {"DOPC": 80, "GM1": 20}),
    ("DOPC + 10% GM3",            {"DOPC": 90, "GM3": 10}),
    ("DOPC + 30% DOPS",           {"DOPC": 70, "DOPS": 30}),
    ("DOPC + 30% POPG",           {"DOPC": 70, "POPG": 30}),
    ("DOPC + 10% cardiolipin",    {"DOPC": 90, "Cardiolipin": 10}),
    ("DOPC + 10% GM1 + 20% DOPS", {"DOPC": 70, "GM1": 10, "DOPS": 20}),
    ("DOPC + 10% GM1 + 30% chol", {"DOPC": 60, "GM1": 10, "Cholesterol": 30}),
    ("Pure DOPC (neutral base)",  {"DOPC": 100}),
    ("DOPC + 40% cholesterol",    {"DOPC": 60, "Cholesterol": 40}),
    ("DPPC + 10% GM1 (gel base)", {"DPPC": 90, "GM1": 10}),
]


def score(comp):
    anionic = sum(v for k, v in comp.items() if k in ANIONIC)
    gang = sum(v for k, v in comp.items() if k in GANGLIOSIDE)
    chol = sum(v for k, v in comp.items() if k == "Cholesterol")
    base = max(comp, key=comp.get)
    s, why = 0.0, []
    if gang >= 5:
        s += 3; why.append(f"ganglioside {gang}% (validated inhibitor)")
    elif gang > 0:
        s += 1.5; why.append(f"ganglioside {gang}%")
    if anionic >= 20:
        s += 2; why.append(f"anionic {anionic}% (strong surface charge)")
    elif anionic >= 5:
        s += 1; why.append(f"anionic {anionic}%")
    if chol >= 30:
        s -= 2; why.append(f"cholesterol {chol}% (promoter)")
    elif chol >= 10:
        s -= 1; why.append(f"cholesterol {chol}%")
    if base in GEL_BASE:
        s -= 1; why.append(f"gel base {base} (poor binding)")
    elif base in ("DOPC", "POPC"):
        s += 0.5; why.append("fluid neutral base")
    cls = ("strong inhibitor" if s >= 3 else "inhibitor" if s >= 1.5
           else "mild/neutral" if s >= 0 else "promoter")
    return round(s, 1), cls, "; ".join(why)


def main():
    rows = []
    for name, comp in FORMULATIONS:
        s, cls, why = score(comp)
        rows.append(dict(formulation=name,
                         composition=", ".join(f"{k} {v}%" for k, v in comp.items()),
                         score=s, predicted=cls, rationale=why))
    rows.sort(key=lambda r: -r["score"])
    with open(os.path.join(OUT, "liposome_formulations_ranked.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["formulation", "composition", "score", "predicted", "rationale"])
        w.writeheader(); w.writerows(rows)

    L = ["# Liposome formulations — predicted ranking for inhibiting α-syn fibrils", "",
         "Base liposome + dopant lipids at mol%. Scored by the validated decision tree applied to the "
         "mixture surface (Yuval's regime: A53T, pH 7.4, high lipid:protein). **Prediction — to test.**",
         "", "| # | formulation | composition | score | predicted | why |", "|--|--|--|--|--|--|"]
    for i, r in enumerate(rows, 1):
        L.append(f"| {i} | **{r['formulation']}** | {r['composition']} | {r['score']} | "
                 f"{r['predicted']} | {r['rationale']} |")
    L += ["", "## Recommended minimal set (if keeping it small)",
          "1. **DOPC + 10% GM1** — the validated strongest inhibitor (this is literally the Martinez/"
          "Gaspar system); the must-test positive.",
          "2. **DOPC + 30% DOPS** (or POPG) — tests the anionic branch in liposome form.",
          "3. **DOPC + 10% GM1 + 30% cholesterol** — does cholesterol antagonise GM1's protection?",
          "4. **DOPC + 40% cholesterol** — predicted promoter (directional/negative control).",
          "5. **Pure DOPC** — neutral base control.",
          "", "_Mechanism in liposome form: inhibition is driven by anionic/ganglioside surface that "
          "binds α-syn and sequesters it at high lipid:protein; cholesterol and gel bases work against "
          "it. Size/curvature and total lipid:protein are secondary knobs to fix across formulations._"]
    open(os.path.join(OUT, "liposome_formulations_ranked.md"), "w").write("\n".join(L))
    print("ranked formulations:")
    for i, r in enumerate(rows, 1):
        print(f"  {i:>2}. {r['formulation']:30} {r['score']:>4}  {r['predicted']}")
    print("-> outputs/liposome_formulations_ranked.csv / .md")


if __name__ == "__main__":
    main()
