# The solvent effect — measured, and why it's a protocol fix (not a math fix)

Yuval's lipids are added "free" from ethanol (or isopropanol for gangliosides), so every well
carries solvent. Measured effect on α-synuclein alone (positive control, no lipid), from exp 2
(the clean run; exp 1's isopropanol point is noise and is ignored):

| solvent | % | endpoint ÷ buffer |
|---|---|---|
| none (buffer) | 0 | 1.00 |
| ethanol | 1 | 0.77 |
| ethanol | 5 | **0.28** |
| isopropanol | 1 | 0.94 |
| isopropanol | 5 | **0.47** |

**More alcohol → less fibril** (ethanol suppresses more than isopropanol). Roughly exponential:
ethanol ≈ exp(−0.28·%), isopropanol ≈ exp(−0.15·%). Stored in `outputs/solvent_factors.json`.

## Why we don't apply a multiplicative "solvent correction"
Tempting idea: divide each lipid's endpoint by its solvent factor to compare across ratios. **It
doesn't work** — it over-corrects, because the solvent and lipid effects **interact**, not multiply.
E.g. DMPC at 50:1 (5% ethanol) gives ~14,600; dividing by 0.28 implies ~52,000 (> buffer) — i.e.
"DMPC strongly promotes", which contradicts its 10:1 (1% ethanol) behaviour. So a simple correction
manufactures a false signal.

## What we do instead
1. **Compare lipids only within the same solvent %** (same ratio). This is the honest comparison and
   is how the calibrated effects were derived.
2. **Protocol fix (recommended to the lab):** hold the **solvent % constant across ratios** — prepare
   lipid stocks concentrated enough that 10:1 and 50:1 both land at, say, **1% solvent**. Then the two
   ratios become directly comparable and the ratio effect (e.g. GM1 needing 50:1) can be read cleanly
   without the solvent confound.
3. Keep a **matched α-syn + solvent control at every % used** (exp 2 already does this) so the solvent
   contribution is always visible.

## For the model
The solvent is treated as an **assay condition to hold fixed / control for**, not a lipid feature.
It does not change the lipid decision tree; it changes how experiments are compared. The ratio effect
(binders need high lipid:protein) stays a qualitative model rule (Rule 5), now supported by GM1
(50:1 abolishes, 10:1 does not) — but it can only be quantified once the solvent % is held constant.
