# Next experiment — the anionic-branch test (decisive for the model)

## Why
After exp 1 + 2 the model is validated for the 8 candidates (7/8 direction; GM1 = inhibitor,
cholesterol/DPPC/DSPC = promoters). The model's **biggest untested claim** is that **anionic
lipids beyond GM1 also reduce** aggregation at Yuval's regime (high ratio, neutral pH). The
calibrated ranking (`outputs/candidates_calibrated.md`) now reads: GM1 (measured) → then GM3,
other gangliosides, cardiolipin, PS, PG (all PRIOR). This experiment tests that branch directly.

## Design (`experiments/anionic_plate_*`)
A53T α-syn 100 µM, pH 7.4, 72–90 h, exp-2 solvent scheme (1% at 10:1, 5% at 50:1), 3 reps.
**66/96 wells — one plate.**

- **Test lipids (prediction: reduce):** GM3, DOPS, POPG, cardiolipin — each at 10:1 & 50:1.
- **Anchors:** GM1 (known reducer) and cholesterol (known promoter) — confirm the assay reproduces
  the established effects on this plate.
- **Matched controls:** α-syn + 1% & 5% ethanol, α-syn + 1% & 5% isopropanol (for GM1/GM3), and
  α-syn in buffer — so each lipid is compared within its own solvent %, and no-protein backgrounds.
- Gangliosides (GM1, GM3) in isopropanol; DOPS/POPG/cardiolipin/cholesterol in ethanol.

## What each outcome tells us
- **Anionics reduce (like GM1):** the model's core mechanism (anionic + high ratio → sequestration)
  is confirmed → anionic headgroup becomes the design lever for new lipids.
- **Anionics DON'T reduce:** GM1 is special (its big sialylated sugar head, not just charge) →
  the model's "anionic branch" is wrong and we re-weight toward the ganglioside/headgroup feature.

Either way it's decisive. Analyse with the same `analyze`-style pipeline → feeds the next re-fit.

## Reminder for the bench
GM3 needs an **isopropanol** stock (like GM1). Keep solvent % matched (1% / 5%); add a quick
turbidity/absorbance read if possible to flag light-scattering from the "free" lipids.
