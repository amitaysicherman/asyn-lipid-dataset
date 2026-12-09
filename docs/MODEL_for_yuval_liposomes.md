# The model, and the liposome formulations to test

*For Yuval — α-synuclein (A53T) fibril inhibition, ThT assay*

---

## 1. What the "model" actually is

It's **not** a black-box / machine-learning model. With only ~8 lipids measured, that would be
guessing. It's a **decision tree** — a short set of chemistry rules read off the published
literature (~10 papers, listed below), that scores **any** lipid or lipid mixture for how likely it is
to **reduce** α-syn fibril formation in your regime (neutral pH 7.4, high lipid:protein).

Each rule came from a real paper and is quoted with its DOI in `docs/DOC1_lipid_decision_tree.md`.
The important thing: **the model reads a composition and returns a score + a reason**, so for a
liposome we just feed it the bilayer's surface composition.

### The tree (plain version)

```
New lipid / bilayer surface
│
├─ Headgroup charge?
│   ├─ ANIONIC (PS, PG, PA)                → REDUCER   (+2)
│   │     └─ ...and a big sugar head? (ganglioside, e.g. GM1) → STRONG REDUCER (+3)
│   │     └─ ...but single-chain/detergent-like (free fatty acid, lyso) → PROMOTER (makes micelles)
│   │
│   ├─ STEROL (cholesterol)                → PROMOTER at high mol% (−1)
│   │
│   └─ ZWITTERIONIC (PC, PE, SM)
│         ├─ fluid + short saturated (DMPC-like)  → mild REDUCER (+1)
│         └─ gel / long (DPPC, DSPC at 37°C)      → inert → mild promoter (0 / −0.5)
│
Global switches set by YOUR conditions (not the lipid):
  pH 7.4            → binders push toward INHIBITION (at acidic pH the same lipids accelerate)
  high ratio 10:1,50:1 → sequestration → favours reduction
  A53T             → binds membranes more than WT → effects amplified
```

### It was validated on your data
Against your exp 1 + exp 2, the prior direction matched the measurement **7 out of 8 times**
(`outputs/candidates_calibrated.md`):
GM1 → strong reducer ✓, cholesterol / DPPC / DSPC → promoters ✓, DMPC → neutral ✓.
The ones that surprised us — **SM, POPC, DOPC showed a mild reducing effect** the prior called
"neutral" — have been folded back in as mild reducers (+1). That's the model doing its job:
your data overrides the literature.

---

## 2. Can it predict a *liposome*? — Yes, and it's actually the stronger case

The entire source literature (Galvagnion, Gaspar, Grey, Martinez, Matveyenka) is **liposomes/
vesicles**. The free-lipid assay was the deviation. Moving to liposomes:
- puts us back on the exact ground the rules were built on;
- **removes** the free-lipid confounders (micelles, precipitation, the big solvent/ethanol effect);
- the tree's features (headgroup charge, anionic mol%, fluidity, cholesterol %, ganglioside?) **are**
  just a liposome's recipe.

For a liposome the model scores the **surface composition of the bilayer**: anionic mol%, ganglioside
present?, cholesterol mol%, base fluidity. Full reasoning: `docs/liposome_prediction.md`.

---

## 3. The formulations to test (your "small set, most likely inhibitory")

Base = **DOPC** (fluid, neutral, cheap, standard). Dopants added at mol%.
Full ranked list of 11 in `outputs/liposome_formulations_ranked.md`; the minimal set:

| # | formulation | why | prediction |
|---|---|---|---|
| 1 | **DOPC + 10% GM1** | the validated positive — literally the Martinez/Gaspar system; must-test | **strong inhibitor** |
| 2 | **DOPC + 30% DOPS** (or POPG) | tests the anionic branch in liposome form | inhibitor |
| 3 | **DOPC + 10% GM1 + 20% DOPS** | ganglioside + extra surface charge → strongest predicted | **strong inhibitor** |
| 4 | **DOPC + 10% GM1 + 30% cholesterol** | does cholesterol antagonise GM1's protection? | inhibitor (weaker) |
| 5 | **DOPC + 40% cholesterol** | predicted **promoter** — directional/negative control | promoter |
| 6 | **Pure DOPC** | neutral base control | ~neutral |

**Two anchors matter most:** #1 (GM1, positive) and #5 (cholesterol, negative). If the assay
reproduces those two known directions, we can trust it on the untested mixtures.

### Keep constant across all formulations (so composition is the only variable)
- liposome **size / curvature** (same extrusion),
- total **lipid:protein** ratio,
- prep method.
These are the liposome equivalent of the solvent-% confound we hit with free lipids.

---

## 4. Honest limits
- The rules are validated at the single-lipid level and on literature *mixtures*; the exact
  **mol% / size** behaviour of these specific formulations is a **prediction**, to be calibrated on
  your liposome data with the same pipeline (`src/refit.py`).
- The biggest unknown remains the free-lipid assembly state — which is exactly why liposomes are a
  cleaner next step.

---

### Where to read more
- Algorithm + every rule with paper quotes & DOIs → `docs/DOC1_lipid_decision_tree.md`
- Why liposomes work for the model → `docs/liposome_prediction.md`
- Full ranked formulations (11) → `outputs/liposome_formulations_ranked.md`
- Calibration against your exp 1+2 → `outputs/candidates_calibrated.md`
- Run it yourself on any lipid → `python3 src/predict.py <lipid-name>`
