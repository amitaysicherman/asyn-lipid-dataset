#!/usr/bin/env python3
"""Design the anionic-branch experiment: the decisive test of the model's main prediction.

The prior says anionic lipids (beyond GM1) should REDUCE aggregation in Yuval's regime.
This plate tests the top untested anionics -- GM3, DOPS, POPG, cardiolipin -- against:
  - GM1  = positive REDUCER anchor (validated twice),
  - Cholesterol = positive PROMOTER anchor (validated in exp 2),
at 10:1 and 50:1, using exp 2's improved solvent scheme (1% solvent at 10:1, 5% at 50:1) and
matched alpha-syn + solvent controls at both percentages.

Gangliosides (GM1, GM3) are dissolved in isopropanol; the rest in ethanol.

Outputs experiments/anionic_plate_layout.csv, anionic_results_template.csv, anionic_plate_grid.txt.
Run: python3 src/design_anionic_experiment.py [protein_uM]   (default 100)
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "experiments")
os.makedirs(OUT, exist_ok=True)

# lipid -> role; gangliosides use isopropanol
TEST = [("GM3", "anionic_test"), ("DOPS", "anionic_test"), ("POPG", "anionic_test"),
        ("Cardiolipin", "anionic_test"),
        ("GM1", "reducer_anchor"), ("Cholesterol", "promoter_anchor")]
GANGLIOSIDES = {"GM1", "GM3"}
RATIOS = [10, 50]
REPLICATES = 3
SOLVENT_PCT = {10: 1.0, 50: 5.0}   # exp 2 scheme


def solvent_for(lipid, ratio):
    s = "isopropanol" if lipid in GANGLIOSIDES else "ethanol"
    return s, SOLVENT_PCT[ratio]


def main():
    protein = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    conds = []
    # controls: buffer, and +/- protein x {1%,5%} x {ethanol,isopropanol}
    conds.append(dict(cond_id="CTRL_buffer", role="control", lipid="", ratio="", lipid_mM="",
                      solvent="none", solvent_pct=0, protein_uM=0, note="buffer + ThT, no protein"))
    conds.append(dict(cond_id="CTRL_protein_buffer", role="control", lipid="", ratio="", lipid_mM="",
                      solvent="none", solvent_pct=0, protein_uM=protein, note="alpha-syn alone (no solvent) = true positive control"))
    for solv in ("ethanol", "isopropanol"):
        for pct in (1.0, 5.0):
            tag = "iPrOH" if solv == "isopropanol" else "EtOH"
            for sign, prot in (("+", protein), ("-", 0)):
                conds.append(dict(cond_id=f"CTRL{sign}_{pct:g}pct_{tag}", role="control", lipid="",
                                  ratio=(50 if pct == 5 else 10), lipid_mM="", solvent=solv,
                                  solvent_pct=pct, protein_uM=prot,
                                  note=f"{'alpha-syn + ' if sign=='+' else ''}{pct:g}% {solv} (matched control)"))
    # lipid conditions
    for lipid, role in TEST:
        for r in RATIOS:
            solv, pct = solvent_for(lipid, r)
            lipid_mM = round(r * protein / 1000.0, 3)
            conds.append(dict(cond_id=f"{lipid}_{r}to1", role=role, lipid=lipid, ratio=r,
                              lipid_mM=lipid_mM, solvent=solv, solvent_pct=pct, protein_uM=protein,
                              note=f"match to CTRL+_{pct:g}pct_{'iPrOH' if lipid in GANGLIOSIDES else 'EtOH'}"))

    # replicate -> wells
    letters = "ABCDEFGH"
    wells = [f"{row}{c}" for c in range(1, 13) for row in letters]
    layout, i = [], 0
    for cond in conds:
        for rep in range(1, REPLICATES + 1):
            layout.append(dict(well=wells[i], replicate=rep, **cond)); i += 1

    with open(os.path.join(OUT, "anionic_plate_layout.csv"), "w", newline="") as f:
        fields = ["well", "cond_id", "role", "lipid", "ratio", "lipid_mM", "solvent",
                  "solvent_pct", "protein_uM", "replicate", "note"]
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader(); w.writerows(layout)

    with open(os.path.join(OUT, "anionic_results_template.csv"), "w", newline="") as f:
        tf = ["cond_id", "lipid", "ratio", "solvent", "solvent_pct", "matched_control",
              "lag_time_h", "t_half_h", "endpoint_RFU", "auc", "rel_endpoint_vs_ctrl", "n_replicates"]
        w = csv.DictWriter(f, fieldnames=tf, extrasaction="ignore")
        w.writeheader()
        for c in conds:
            if c["role"] == "control":
                continue
            tag = "iPrOH" if c["lipid"] in GANGLIOSIDES else "EtOH"
            w.writerow(dict(cond_id=c["cond_id"], lipid=c["lipid"], ratio=c["ratio"],
                            solvent=c["solvent"], solvent_pct=c["solvent_pct"],
                            matched_control=f"CTRL+_{c['solvent_pct']:g}pct_{tag}", n_replicates=REPLICATES))

    # grid
    grid = {r: {c: "" for c in range(1, 13)} for r in letters}
    for L in layout:
        grid[L["well"][0]][int(L["well"][1:])] = L["cond_id"].replace("CTRL", "·") + f".{L['replicate']}"
    with open(os.path.join(OUT, "anionic_plate_grid.txt"), "w") as f:
        f.write(f"Anionic-branch plate - A53T a-syn {protein} uM, pH 7.4 (Greiner 655090)\n")
        f.write(f"{len(conds)} conditions x {REPLICATES} reps = {len(layout)} wells\n\n")
        f.write("    " + "".join(f"{c:>18}" for c in range(1, 13)) + "\n")
        for r in letters:
            f.write(f"{r}  " + "".join(f"{grid[r][c]:>18}" for c in range(1, 13)) + "\n")

    print(f"protein {protein} uM | {len(conds)} conditions ({len(TEST)} lipids x2 + "
          f"{len(conds)-2*len(TEST)} controls) | wells={len(layout)}/96")
    print("Lipid conditions (lipid, mM, solvent):")
    for c in conds:
        if c["role"] != "control":
            print(f"  {c['cond_id']:16} {c['lipid_mM']} mM  {c['solvent_pct']:g}% {c['solvent']}  [{c['role']}]")


if __name__ == "__main__":
    main()
