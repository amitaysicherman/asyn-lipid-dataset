# Predicting lipid effects on α-synuclein fibril formation — one-page summary

**Aim.** Predict which lipids / lipid formulations **reduce** α-synuclein (α-syn) fibril formation
(ThT assay), to prioritise wet-lab experiments and, ultimately, design deliverable particles.
*Collaboration: Amitay Sicherman, Kira Radinsky's lab, Avi Schroeder's lab (Technion).*

## The model (interpretable decision tree)
A lipid's effect is scored from its **membrane properties**, pinned to Yuval's assay (A53T, pH 7.4,
high lipid:protein → binders *reduce*):

| feature | effect on fibrils |
|---|---|
| **anionic headgroup** (PS, PG, cardiolipin, **ganglioside**) | **reduce** (binds α-syn → sequesters at high ratio); gangliosides strongest |
| zwitterionic **PC / PE / SM**, fluid | mild / neutral (slight protection) |
| **cholesterol** (high %) | **promote** (↑ membrane hydrophobicity) |
| **gel / long saturated** (DPPC, DSPC) | promote / non-protective |
| single-chain (free fatty acid) | promote (detergent micelles) |

Built from ~10 primary papers; every rule is cited (`DOC1_lipid_decision_tree.md`).

## It was validated on Yuval's data (2 experiments)
**7/8 candidates matched the predicted direction.** Robust results:
- **GM1 at high ratio (50:1) completely abolishes aggregation** (confirmed twice) — the strongest, cleanest result; ratio-dependent (does little at 10:1).
- **Cholesterol, DPPC, DSPC promote** aggregation — as predicted.
- Fluid PCs (DMPC/DOPC/POPC/SM) give mild protection.
- **Methodological finding:** the carrier **solvent itself suppresses aggregation** (more alcohol → fewer fibrils), so lipids must be compared within the same solvent %, and solvent % should be held constant across conditions.

## Suggestions / next steps
1. **Anionic-branch experiment (decisive):** test **GM3, DOPS, POPG, cardiolipin** (vs GM1 & cholesterol anchors). The model predicts these also reduce; confirming it makes "anionic headgroup" the design lever for new lipids. *(Plate ready.)*
2. **Move to liposome formulations** (Yuval's pivot, toward deliverable particles) — this suits the model *better* than free lipids (the source literature is liposomes; it removes the micelle/precipitation/solvent confounders). Minimal set to prepare:
   - **DOPC + 10% GM1** — validated strongest inhibitor (must-test positive)
   - **DOPC + 30% DOPS** (or POPG) — anionic branch in liposome form
   - **DOPC + 10% GM1 + 30% cholesterol** — does cholesterol antagonise GM1?
   - **DOPC + 40% cholesterol** (negative) and **pure DOPC** (base control)
   - *Hold liposome size and lipid:protein ratio constant across formulations.*
3. **Protocol:** keep matched α-syn + solvent controls; fix solvent % across ratios.

## How it improves
Each new experiment is folded in automatically (`refit.py`): the measured effects anchor the tested
lipids, the rules carry the untested ones. A learned model (with uncertainty, for active learning)
becomes worthwhile once ~25–40 chemically diverse lipids/formulations are measured — the anionic and
liposome runs start building that.

## Honest limits
Predictions outside the measured set are a **literature/mechanistic prior**, not fact; direction is
valid only in Yuval's regime (pH 7.4, high ratio); exact mol%/size behaviour of liposomes is still to
be calibrated on data.

*All code, data, rules and plate designs: `github.com/amitaysicherman/asyn-lipid-dataset`.*
