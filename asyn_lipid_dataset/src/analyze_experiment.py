#!/usr/bin/env python3
"""General analyzer for a Yuval ThT experiment xlsx -> per-condition endpoints vs matched control.

One registry entry per experiment (file, protein, solvent % per ratio, ganglioside set). Adding a
new experiment (e.g. the anionic plate) = one entry, then `python3 src/analyze_experiment.py`.

Reads the 'Final' sheet (Time [hr] + one mean-curve column per condition). Matches each lipid to
'Control+ <pct>% <solvent>' at its ratio's solvent %. Emits per experiment:
  experiments/<key>_curves.csv, experiments/<key>_results.csv
and prints a summary. Downstream: build_yuval_measurements.py consumes the *_results.csv.
"""
import csv
import os
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXP = os.path.join(ROOT, "experiments")
UP = "/root/.claude/uploads/4a60ad49-28f2-515d-9ffe-1a5f16bf82c1"

# registry: key -> config
EXPERIMENTS = {
    "exp1": dict(file=f"{UP}/593af1ad-261022_Lipid_with_AS_first_exp_results.xlsx",
                 protein=50, solvent_pct={10: 2.0, 50: 10.0, 5: 10.0}, gang={"GM1"}),
    "exp2": dict(file=f"{UP}/cd3fe475-261125_AS_lipids_results.xlsx",
                 protein=50, solvent_pct={10: 1.0, 50: 5.0, 5: 5.0}, gang={"GM1"}),
    # add the anionic export here when it arrives, e.g.:
    # "exp3_anionic": dict(file="<path>.xlsx", protein=100,
    #                      solvent_pct={10:1.0,50:5.0}, gang={"GM1","GM3"}),
}
LIPID_PREFIXES = ("GM1", "GM3", "CHOL", "SM", "DMPC", "DPPC", "DSPC", "DOPC", "POPC",
                  "DOPS", "POPG", "Cardiolipin", "REAAM")


def load_final(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb["Final"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = [str(h).strip() if h is not None else "" for h in rows[0]]
    times, series = [], {h: [] for h in hdr[1:] if h}
    cols = [(i, h) for i, h in enumerate(hdr) if i > 0 and h]
    for r in rows[1:]:
        if not isinstance(r[0], (int, float)):
            continue
        times.append(float(r[0]))
        for i, h in cols:
            v = r[i]
            series[h].append(float(v) if isinstance(v, (int, float)) else float("nan"))
    return times, series


def metrics(times, y):
    yy = [v for v in y if v == v]
    if len(yy) < 5:
        return {}
    base = sum(y[:3]) / 3.0
    plateau = sum(sorted(yy)[-5:]) / 5.0
    rise = plateau - base
    auc = 0.0
    for i in range(1, len(times)):
        a, b = y[i-1] - base, y[i] - base
        if a == a and b == b:
            auc += 0.5 * (a + b) * (times[i] - times[i-1])
    thalf = None
    if rise > 8:
        thr = base + 0.5 * rise
        for i in range(1, len(times)):
            if y[i] >= thr:
                thalf = round(times[i], 1); break
    return dict(base=round(base, 1), endpoint=round(plateau, 1), max=round(max(yy), 1),
                rise=round(rise, 1), auc=round(auc), t_half_h=thalf, grew=int(rise > max(8, 0.2 * base)))


def control_name(cfg, cond):
    r = 50 if "50:1" in cond else (10 if "10:1" in cond else 5)
    pct = cfg["solvent_pct"].get(r, 5.0)
    base = cond.split(" ")[0]
    solv = "ISO+ddw" if base in cfg["gang"] else "ethanol"
    return f"Control+ {pct:g}% {solv}"


def analyze(key, cfg):
    times, series = load_final(cfg["file"])
    M = {h: metrics(times, y) for h, y in series.items()}
    with open(os.path.join(EXP, f"{key}_curves.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["time_h"] + list(series.keys()))
        for i, t in enumerate(times):
            w.writerow([t] + [series[h][i] for h in series])
    lipids = [h for h in series if any(h.startswith(p) for p in LIPID_PREFIXES) and not h.startswith("C:")]
    out = []
    for cond in lipids:
        m = M.get(cond, {})
        ctrl = control_name(cfg, cond)
        cm = M.get(ctrl, {})
        rel = round(m.get("endpoint", 0) / cm["endpoint"], 3) if cm.get("endpoint") else ""
        out.append(dict(condition=cond, endpoint=m.get("endpoint"), control=ctrl,
                        control_endpoint=cm.get("endpoint"), rel_endpoint=rel,
                        t_half_h=m.get("t_half_h"), grew=m.get("grew")))
    with open(os.path.join(EXP, f"{key}_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    # solvent factors (control+ endpoints normalised to buffer) for the solvent model
    buf = M.get("Control+ phosphate buffer", {}).get("endpoint")
    sf = {}
    for h, m in M.items():
        if h.startswith("Control+") and ("ethanol" in h or "ISO" in h) and buf:
            sf[h] = round(m["endpoint"] / buf, 3)
    return out, sf, (M.get("Control+ phosphate buffer", {}).get("endpoint"))


def main():
    allsf = {}
    for key, cfg in EXPERIMENTS.items():
        if not os.path.exists(cfg["file"]):
            print(f"skip {key}: file missing"); continue
        out, sf, buf = analyze(key, cfg)
        allsf[key] = dict(buffer=buf, factors=sf)
        print(f"[{key}] {len(out)} lipid conditions, buffer+ endpoint={buf}")
        for h, v in sf.items():
            print(f"     {h:26} = {v} x buffer")
    import json
    json.dump(allsf, open(os.path.join(ROOT, "outputs", "solvent_factors.json"), "w"), indent=2)
    print("-> experiments/<key>_results.csv, outputs/solvent_factors.json")


if __name__ == "__main__":
    main()
