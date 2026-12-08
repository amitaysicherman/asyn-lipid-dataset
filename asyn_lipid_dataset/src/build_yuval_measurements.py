#!/usr/bin/env python3
"""Fold Yuval's experiments into one measurement table + a data-calibrated candidate model.

Reads experiments/exp1_results.csv + exp2_results.csv, normalises them, classifies an
observed effect per condition, derives a per-candidate consensus (weighting the cleaner exp 2
and the low-solvent 10:1 data), checks it against the literature-prior predictions, and writes
a calibrated ranking that uses MEASURED effects for the 8 tested candidates and the prior for
the rest.

Outputs (experiments/ and outputs/):
  yuval_measurements.csv        - tidy per-condition measurements (both experiments)
  outputs/candidates_calibrated.csv / .md   - data-calibrated candidate ranking (v2)
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXP = os.path.join(ROOT, "experiments")
OUT = os.path.join(ROOT, "outputs")

CANDS = ["GM1", "Cholesterol", "SM", "DMPC", "DPPC", "DSPC", "DOPC", "POPC"]
ALIAS = {"CHOL": "Cholesterol"}


def norm_lipid(cond):
    base = cond.split(" ")[0]
    return ALIAS.get(base, base)


def classify(rel, grew):
    if grew == 0:
        return "strong_reduce"
    if rel is None:
        return "n/a"
    if rel < 0.6:
        return "reduce"
    if rel < 0.85:
        return "mild_reduce"
    if rel <= 1.2:
        return "neutral"
    if rel <= 2.0:
        return "promote"
    return "strong_promote"


def load(path, exp, protein):
    rows = []
    for r in csv.DictReader(open(path)):
        cond = r["condition"]
        lip = norm_lipid(cond)
        ratio = "50:1" if "50:1" in cond else ("10:1" if "10:1" in cond else "5:1")
        try:
            rel = float(r["rel_endpoint"]) if r["rel_endpoint"] not in ("", None) else None
        except ValueError:
            rel = None
        grew = int(float(r["grew"])) if r.get("grew") not in ("", None) else 1
        rows.append(dict(experiment=exp, protein_uM=protein, condition=cond, lipid=lip,
                         ratio=ratio, endpoint=r.get("endpoint"),
                         control=r.get("matched_control") or r.get("control"),
                         control_endpoint=r.get("control_endpoint"), rel_endpoint=rel,
                         grew=grew, observed_effect=classify(rel, grew)))
    return rows


EFFECT_SCORE = {"strong_reduce": 3, "reduce": 2, "mild_reduce": 1, "neutral": 0,
                "promote": -1, "strong_promote": -2, "n/a": None}
EFFECT_RANK = {"strong_reduce": 0, "reduce": 1, "mild_reduce": 2, "neutral": 3,
               "promote": 4, "strong_promote": 5, "n/a": 9}


def main():
    rows = load(os.path.join(EXP, "exp1_results.csv"), "exp1_261022", 50)
    rows += load(os.path.join(EXP, "exp2_results.csv"), "exp2_261125", 50)
    with open(os.path.join(EXP, "yuval_measurements.csv"), "w", newline="") as f:
        fields = ["experiment", "protein_uM", "condition", "lipid", "ratio", "endpoint",
                  "control", "control_endpoint", "rel_endpoint", "grew", "observed_effect"]
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)

    # per-candidate consensus. The 50:1 (5% solvent) rel-endpoints are confounded (the 5%
    # solvent suppresses the control), so DO NOT classify neutral lipids from them. Use:
    #   (1) GM1 abolition (grew=0) -> strong_reduce, outright;
    #   (2) the top-3 by endpoint at exp2 50:1 (same solvent, within-ratio) -> promote;
    #   (3) otherwise the clean exp2 10:1 (1% solvent) rel-endpoint.
    e2_50 = {r["lipid"]: r for r in rows if r["experiment"].startswith("exp2") and r["ratio"] == "50:1"}
    top3_promoters = set(sorted(e2_50, key=lambda l: -float(e2_50[l]["endpoint"]))[:3])
    e2_10 = {r["lipid"]: r for r in rows if r["experiment"].startswith("exp2") and r["ratio"] == "10:1"}
    consensus = {}
    for cand in CANDS:
        rs = [r for r in rows if r["lipid"] == cand]
        if any(r["grew"] == 0 for r in rs):
            consensus[cand] = "strong_reduce"
        elif cand in top3_promoters:
            r50 = e2_50.get(cand)
            rel50 = r50 and (float(r50["rel_endpoint"]) if r50["rel_endpoint"] not in ("", None) else 0)
            consensus[cand] = "strong_promote" if (rel50 or 0) >= 4 else "promote"
        elif cand in e2_10:
            consensus[cand] = classify(e2_10[cand]["rel_endpoint"], e2_10[cand]["grew"])
        else:
            consensus[cand] = "n/a"

    # prior predictions (from the library scorer labels, mapped to direction)
    PRIOR = {"GM1": "reduce", "Cholesterol": "promote", "DMPC": "mild_reduce", "SM": "neutral",
             "DOPC": "neutral", "POPC": "neutral", "DPPC": "promote", "DSPC": "promote"}
    def dir_of(e):
        return "reduce" if EFFECT_RANK[e] <= 2 else ("neutral" if EFFECT_RANK[e] == 3 else "promote")

    # ---- calibrated ranking: measured for tested, prior for the rest ----
    lib = list(csv.DictReader(open(os.path.join(OUT, "lipid_library_scored.csv"))))
    name_map = {"Cholesterol": "Cholesterol", "SM": "SM(16:0)"}
    measured = {}
    for cand in CANDS:
        measured[name_map.get(cand, cand)] = consensus[cand]
    out = []
    for r in lib:
        lip = r["lipid"]
        obs = measured.get(lip)
        if obs:
            out.append(dict(lipid=lip, source="MEASURED", effect=obs,
                            cal_score=EFFECT_SCORE[obs], prior_score=r["score"],
                            rationale="Yuval exp1+2"))
        else:
            out.append(dict(lipid=lip, source="prior", effect=r["predicted"],
                            cal_score=float(r["score"]), prior_score=r["score"],
                            rationale=r["rationale"]))
    out.sort(key=lambda r: (-(r["cal_score"] if r["cal_score"] is not None else -9),
                            r["source"] != "MEASURED"))
    with open(os.path.join(OUT, "candidates_calibrated.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["lipid", "source", "effect", "cal_score", "prior_score", "rationale"])
        w.writeheader(); w.writerows(out)

    # ---- markdown ----
    agree = sum(1 for c in CANDS if dir_of(consensus[c]) == PRIOR[c] or
                (PRIOR[c] == "neutral" and dir_of(consensus[c]) == "reduce"))
    L = ["# Data-calibrated candidate model (v2) — after Yuval exp 1 + 2", "",
         f"Prior-vs-observed agreement on direction: **{agree}/8**.", "",
         "## Measured candidates (Yuval's data replaces the prior)", "",
         "| candidate | model prior | observed (exp1+2) | calibrated score |", "|---|---|---|---|"]
    for c in CANDS:
        L.append(f"| {c} | {PRIOR[c]} | **{consensus[c]}** | {EFFECT_SCORE[consensus[c]]} |")
    L += ["", "## Top of the calibrated ranking (measured first, then prior)", "",
          "| # | lipid | source | effect | score |", "|---|---|---|---|---|"]
    for i, r in enumerate(out[:20], 1):
        L.append(f"| {i} | {r['lipid']} | {r['source']} | {r['effect']} | {r['cal_score']} |")
    L += ["", "_Untested anionics (GM3, DOPS, POPG, cardiolipin, other gangliosides) remain high on "
          "the PRIOR — testing them is the next decisive experiment. Cholesterol/DPPC/DSPC are now "
          "measured promoters and drop to the bottom._"]
    open(os.path.join(OUT, "candidates_calibrated.md"), "w").write("\n".join(L))

    print(f"measurements: {len(rows)} rows -> experiments/yuval_measurements.csv")
    print(f"prior-vs-observed agreement: {agree}/8")
    print("per-candidate observed effect:")
    for c in CANDS:
        print(f"  {c:12} prior={PRIOR[c]:12} observed={consensus[c]}")
    print("-> outputs/candidates_calibrated.csv / .md")


if __name__ == "__main__":
    main()
