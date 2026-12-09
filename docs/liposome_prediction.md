# Can the model predict liposome ↔ α-synuclein interaction? — Yes (and better than free lipids)

Yuval is considering moving from free lipids to **liposome formulations** (toward deliverable
particles): a base liposome + a few relevant lipids, kept to a small set. Question: can the model
predict a liposome's interaction with α-syn?

## Short answer: yes, and it's actually the model's strongest footing
- **The source literature is almost entirely liposomes/vesicles** (Galvagnion, Gaspar, Grey, Martinez,
  Matveyenka — all SUV/LUV). The *free-lipid* assay was the deviation. So liposomes bring us back onto
  the exact ground the rules were built on.
- Moving to liposomes **removes the free-lipid confounders** we hit: micelle formation, precipitation,
  and the large solvent effect. Cleaner data, better predictions.
- The decision tree **is** a membrane-binding model — its features (headgroup charge, anionic mol%,
  fluidity, cholesterol content, ganglioside presence) are exactly a liposome's composition.

## What changes for a liposome (vs a single lipid)
The relevant quantity becomes the **surface composition of the bilayer**:
- **anionic mol %** (PS/PG/cardiolipin/ganglioside) → surface charge → α-syn binding → at high
  lipid:protein, sequestration → **inhibition**;
- **ganglioside present** → strongest (GM1 liposomes are the validated inhibitor — Martinez/Gaspar);
- **cholesterol mol %** → promoter (measured);
- **base fluidity** (fluid DOPC/POPC good; gel DPPC/DSPC poor);
- secondary knobs to **hold fixed** across formulations: liposome **size/curvature**, total
  **lipid:protein** ratio, and prep method.

## Predicted formulation ranking (full list + a minimal set)
See `outputs/liposome_formulations_ranked.md`. Top predictions:
1. **DOPC + 10% GM1** — strongest, validated system (the must-test positive).
2. **DOPC + 10% GM1 + 20% DOPS** / **DOPC + 10% GM3** — ganglioside + extra anionic.
3. **DOPC + 30% DOPS** or **+30% POPG** — the anionic branch in liposome form.
4. Directional controls: **+30–40% cholesterol** (predicted to *worsen*), **pure DOPC** (neutral).

**Minimal 4–5 formulation set** (matches "pick a few, not a huge screen") is listed in that file.

## Honest caveats
- The rules are validated at the *single-lipid* level and on *literature* mixtures (DOPC:GM1 9:1,
  DMPC:DMPS, synaptic mimics, cholesterol mixes) — the exact mol%/size behaviour is a **prediction**,
  calibrated as Yuval's liposome data comes in (same `refit.py` pipeline).
- Keep **size and total lipid:protein constant** across formulations, or they confound the composition
  effect (just like solvent % did for free lipids).
- A first liposome run should include **GM1 (positive) and a cholesterol-rich (negative)** anchor to
  confirm the assay reproduces the known directions before trusting the new formulations.
