# AMENDMENTS_PROPOSED.md

These are proposals only, and I have not acted on any of them. They were written on 2026-10-29 during Step 0 preflight. No simulation or compute had run and no results had been seen. The numbers below come from the GCLF in CRITERIA §4.2 and an **illustrative** number-count slope (dlogN/dm = 0.35, because the real value is [FILL]). They are back-of-envelope estimates, not results.

Because CRITERIA.md is not yet committed, the author can resolve these by editing it before the freeze (filling [FILL] items is pre-registration, not an amendment).

## P1. Fiducial test-set size is likely infeasible on this machine
- §4.4 requires ≥200,000 GCs in **every** observed-i bin. The GCLF puts m_TO,i = 23.0, σ = 1.5. The rarest bins (<21 and >25) each hold ~9.1% of GCs, so the fiducial set needs ~2.2M GCs.
- At 1:34 (i<24) and power-law counts out to i = 27, the within-bin galaxy:GC ratios come out to roughly 19, 28, 62, 214 and 2750 for bins 21-22 through >25. That implies **~7e8 test galaxies** for the fiducial configuration alone.
- At ~20 float32 values per source, that is ~55 GB. **Free disk is 35 GiB and RAM is 16 GB.**
- The cost of Monte Carlo marginalization is about N_test × N_latent × 5 bands × 2 classes. With N_latent ~1e5 that is ~1e14 kernel evaluations, which is days to weeks on an M2.
- Options for the author:
  - (a) Change the requirement to "≥200,000 GCs per bin, contaminants per bin sized by the FP gate" and reweight to the declared class ratio. Precision then comes from importance-weighted counts. This would need a declared weighting rule.
  - (b) Run on larger hardware.
  - (c) Lower the per-bin sizes.

## P2. GBDT cross-check at N_GC = 1e7 is infeasible as written
- §4.4 says contaminants scale to the class ratio. At 1e7 GCs, that means ~3e8 or more training contaminants, which won't fit in 16 GB RAM.
- The same options as P1(a)/(b) apply, for example class-weighted training with a declared, fixed contaminant cap.

## P3. The <21 bin is GATED by construction
- Galaxy counts are defined only for 21 < i < 27 (§4.3). The only galaxies in observed i < 21 are ones scattered down by noise, so the bin can't reach ≥100 false positives.
- The bin will be GATED in every configuration. Should that be stated in advance, or should the count range be extended?

## P4. c = 0.3 cells at non-fiducial grid points are GATED by construction
- Non-fiducial grid points have ≥50,000 GCs per bin (§4.4). At c = 0.3 that gives ~15,000 true positives, which is below the 20,000-GC gate.
- Every c = 0.3 cell off-fiducial would be GATED, and c = 0.3 is the paper's regime. Raising the off-fiducial minimum to ≥67,000 would avoid this.
- V1 uses c = 0.5 (25,000 true positives), so V1 itself is unaffected.

## P5. Ambiguity: does the per-bin Set A bound condition on bin membership?
- Bins are defined on observed i. If the Set A likelihood ratio is computed within a bin, it implicitly uses magnitude information: the within-bin class prior and the within-bin p(colors | class, bin).
- The alternative is the pooled Set A likelihood ratio, evaluated per bin. That stays "colors only" but is not optimal within a bin.
- This choice changes the bound and V3 (C − A). Please state which one is meant.

## P6. Design concern: V1 includes the depth-shift axis
- V1 requires the Set A bound to be on one side of 0.8 at every non-gated grid point, and Δ ∈ {−1, …, +1} is one of the axes. Depth is a known survey parameter, not a modeling assumption.
- Any sizeable depth dependence across 0.8 makes V1 ASSUMPTION-DEPENDENT almost automatically. Should V1 be evaluated per Δ instead?
- This is flagged only; it is the author's call.

## P7. Data dependencies on the paper
- The fallback depth presets (§4.1, Table 3) and M0's hyperparameter search ("as in the paper's description") both need arXiv:2512.17644v2 to be fetched and logged.
- If the paper's description of the search is incomplete, M0 needs a declared default search range.

## P8. Two SSP builds
- The fallback second library (Padova + BaSeL) needs python-fsps compiled with different flags, so two separate builds or environments are required.
- This is a logistics note, not a rule change.

---
## Added 2026-10-29 after checking sources (still no compute, no results seen)

## P9. The paper is a 3-class classifier; Phase 1 is 2-class
- arXiv:2512.17644v2 classifies GC, galaxy and star, and its MLP has 3 softmax outputs. M0/M1 here are GC vs galaxy (arm S is secondary).
- The replication comparison (§8) should say this. It is not like-for-like.

## P10. M0/M1 tuning details are missing from the paper
- The RF search ranges and n_iter are not given, and neither are the MLP optimizer, learning rate or epochs.
- "Hyperparameter search as in the paper's description" can't be fully reproduced. I propose declaring the ranges in CRITERIA (or PLAN.md, logged before running) and labelling M0/M1 as "paper-like, ranges author-declared".

## P11. Galaxy counts and p(z) are used outside the range where they're valid
- The count slope 0.31 is stated for 20.5 < i < 25.5, but §4.3 uses 21 < i < 27. That extrapolates 1.5 mag, into the range where counts are known to flatten.
- The Science Book z0(i) relation is for magnitude-*limited* samples, measured for 21.5 < i < 23. It is not a p(z) at fixed magnitude.
- I tried deriving p(z | i) from it, as d/di[N(<i) p(z | <i)]. The result goes **negative at low z for i ≲ 22** (at i = 21.5, d ln/di at z→0 = 0.714 − 0.820 < 0). So the derived version isn't usable as-is.

---
## Resolution status (2026-10-29, before the freeze)
These were all resolved by pre-freeze edits to CRITERIA.md, made at the author's explicit request. They are not amendments, because no compute had run.
- P1, P2: resolved (§4.4 subsampling and importance weighting; gates count raw sources; §7 cross-check uses the same scheme).
- P3: resolved (§4.5 states in advance that the <21 bin is GATED).
- P4: resolved (§4.4 off-fiducial minimum raised to 67,000).
- P5: resolved (§3: per-bin likelihood ratio using bin membership, for all methods).
- P6: resolved (§8 V1 evaluated per depth setting; single-point label).
- P7: resolved (§4.1 depths from Table 3; §6 declared M0/M1 hyperparameters).
- P8: noted (two python-fsps builds).
- P9: resolved (§8 replication caveat; arm S in §4.3).
- P10: resolved (§6 declared settings).
- P11: resolved (§2 non-claims; §4.3 fixed p(z); slope axis kept with 0.25).

---
## P12. SSP libraries as written in §5 don't match current FSPS (raised 2026-10-29, after the freeze, before any compute; no results seen)
- FSPS commit `b6600ff` (2026-09-28, DATA_LOG #12) defaults to **MIST + C3K_LR**. CRITERIA §5 says "FSPS default (MILES + MIST)", which is internally inconsistent for this version.
- **BaSeL is no longer a compile option.** The spectral libraries are C3K_LR, C3K_HR and MILES. So "FSPS Padova + BaSeL" can't be built from current FSPS.
- MILES in this version comes on an extended wavelength grid (91 Å – 10⁸ Å; the MILES range is padded with a theoretical library). It therefore covers ugrizy at all simulated redshifts. Padova2007 isochrones are present.
- python-fsps 0.5.0 (PyPI) ships prebuilt wheels with default flags. Any non-default library needs a source build with flags.
- Options:
  1. Fiducial **MILES + MIST** (the library named in §5), second **Padova + C3K_LR**. The second differs from the fiducial in both isochrones and spectra, which matches §5's stated intent ("changes isochrones and spectral library"). *Recommended.*
  2. Fiducial MILES + MIST, second Padova + MILES (isochrones only).
  3. Pin an older FSPS commit that still has BaSeL for the second library. This mixes code versions.
  4. Use §5's declared fallback: library sensitivity "not assessed", and every verdict labelled "conditional on a single SSP library".
- Because CRITERIA.md is frozen, any of options 1–3 must be recorded in AMENDMENTS.md (timestamp, change, reason, "no results seen").

---
## P13. torch from the Sherlock module (2.4.1), not ~2.15.0 via pip (raised 2026-10-30, environment build, no results seen)
- HANDOFF §3.5 asks for torch "closest to 2.15.0" for the node's CUDA. The pip CUDA wheel does not fit: build job 50328971 failed with ENOSPC in `$HOME` (15 GB quota full; `$GROUP_HOME` 99% full).
- Author chose (2026-10-30) the Sherlock module `py-pytorch/2.4.1_py312` (reports `2.4.0a0`, CUDA 12.6, cuDNN 9.4), exposed to `.venv` through a `.pth` file. Runtime jobs must `ml math py-pytorch/2.4.1_py312`.
- Consequence: the module torch needs numpy 1.x, so both venvs pin `numpy<2` (laptop lock has numpy 2.4.6). Same pin in both, so the two SSP builds differ only in FSPS flags.
- Environment-only; no threshold, gate, verdict or simulator parameter changes.

---
## P14. §4.4 test-set quotas have no stopping rule for bins the A2 cut empties (raised 2026-10-30, while writing `gccap/sample.py`; no results seen, no simulation run)
- §4.4 asks for ≥ 200,000 GCs (fiducial; ≥ 67,000 elsewhere) **per observed-i bin**, GCs unweighted from the true GCLF. A2 states in advance that at SV depth the faint bins will be sparse. For a bin where few GCs survive the cut, "draw until the quota is met" may need an unbounded number of draws. Contaminants have the same issue per bin (§4.4 caps kept contaminants at 5 × 10⁶ per bin, but not the number drawn).
- CRITERIA says nothing about when to stop. The choice only decides how far short a nearly-empty bin falls, and such a bin is GATED either way if it can't reach the 20,000-TP gate at c = 0.3 (≥ 67k GCs). No threshold, gate or verdict rule is affected.
- Proposal (implementation constant, not a design change): stop drawing a class when every bin meets its quota **or** a fixed draw cap is reached, whichever comes first. Bins short of quota are reported with their actual counts; the gates decide GATED as usual. Suggested caps, fixed before any run: **GC draws ≤ 5 × 10⁷ per configuration; contaminant draws ≤ 5 × 10⁸ per class per configuration.** (Memory and time: about 1 h of interpolation per configuration on one node at those caps; to be measured on the pilot.)
- Alternative: importance-sample GCs in true magnitude to fill faint bins. Not recommended: CRITERIA/PLAN have GCs unweighted, and it would change the precision estimator.
- `sample.build_test` takes the caps as arguments; no production test set will be built until the author decides.

---
## P15. Required test "noise-free GC colors plausible" FAILS for Padova + C3K_LR (raised 2026-10-30, Step 2 pilot test job 50351936; no bound, method or verdict results exist)
- Test: 200,000 GC draws (pilot seeds) per library and [Fe/H] width; bounds declared in RUN_LOG before any grid existed (u−g 0.7–2.2, g−r 0.2–1.0, r−i 0.0–0.6, i−z −0.2–0.5, z−y −0.3–0.4).
- **MIST + MILES: PASS** at σ = 0.3 and 0.45 (u−g 0.99–1.97; all colors inside bounds).
- **Padova + C3K_LR: FAIL** at σ = 0.3: u−g max **2.58** (99.5th pct 1.94). Not yet evaluated at σ = 0.45 (test stops at first failure).
- Cause (grid inspection, `results/grids/padova_c3k_gc.npz`): Padova2007 isochrones end at Z = 0.03 ([Fe/H] ≈ +0.2) and FSPS clamps them, but C3K_LR spectra extend to +0.5 and are not clamped. Beyond +0.2 the SSP pairs the last isochrone with ever more metal-rich spectra, and u−g climbs from 1.98 (+0.2) to 2.58 (+0.5, 13 Gyr). MIST covers +0.5 and gives ≤ 2.02 there. This is the PLAN ⚑F4 rule ("keep draws, FSPS clamps") doing what it says, not a code bug.
- Affected: draws with [Fe/H] ≳ +0.3, about 0.2% of GCs at σ = 0.3 and more at σ = 0.45 (lib_padova and corner_a only).
- Options (author decides; nothing changed):
  1. Keep F4 as is, accept the test result as a documented model property of the second library, and report the test as FAILED-with-cause.
  2. Clamp drawn [Fe/H] (for spectra as well as isochrones) to each library's isochrone range, so the SSP is self-consistent. Changes F4.
  3. Redraw GC [Fe/H] outside the isochrone range (truncates the declared mixture). Changes F4 and the prior.
- The plausibility bounds themselves are not changed.

**Resolutions (author, 2026-10-30 13:47:53 -0700):** P14 → AMENDMENTS.md A3 (caps as proposed). P15 → option 1: keep PLAN ⚑F4 unchanged; the Padova GC color test is reported as FAILED with its documented cause (model property of the second library), and does not block Step 3. Bounds unchanged.

## P16. Test-set GCs subsampled to the §4.4 quota per bin (raised 2026-11-05 after test sets 51223020 were built; no bound, method or verdict results exist)
- The test sets kept every GC drawn before the stopping rule triggered, 10.7M–34.2M rows per config. §4.4 says "≥ 200,000 / ≥ 67,000 GCs per bin", so this is compliant, but it puts the bound at ~3,000+ GPU-h.
- **Author decision (2026-11-05, in session):** in each bin with more than the quota, subsample GCs uniformly without replacement to exactly the quota (seed key (config, test, 1)). Kept GCs are weighted n_b / quota, so the within-bin class ratio is unchanged. Contaminants are untouched. Bins below quota keep all GCs. `scripts/subsample_test.py` → `results/test_sub/`. The originals are kept in `results/test/`.
- Still satisfies "≥ quota", so no CRITERIA rule changes. Recorded here so the author can decide whether it belongs in AMENDMENTS.md (CRITERIA §9.3). Seen before the decision: only the test-set row counts, no scores.

## P17. Set C bound: +inf scores where the contaminant bank has no support (raised 2026-11-09, after fiducial bound 51246207/51246210; fiducial Set C/A score files seen, no gate, cross-check, method or verdict results exist)
- Fiducial Set C, both banks: **154,216 / 154,461 of 200,000 GCs in the <21 bin (77%) score +inf**: the contaminant likelihood is exactly 0 in float64 (log p(f|cont) = −inf). No other class or bin has an infinite score. Found by `scripts/checks/check_scores.py` and `nonfinite_rows.py`.
- Part of this is a bug, fixed in the same commit as this entry: `TopUp` tested `ess < 50`, which is False for NaN, so zero-likelihood objects were never sent to the 4× bank. Set C will be re-scored with the fix. A 4× bank is not expected to give support where the 4e6 bank had none 7σ away, so most +inf scores probably remain. The count after re-scoring will be added here.
- Interpretation: bright GCs (i < 21) lie in a region of flux space with no contaminant latents nearby. The bound treats them as perfectly separable, but that reflects the bank's resolution and is not a measurement. The <21 bin is GATED by construction (CRITERIA §4.5), so no verdict depends on it directly. But the scores feed pooled and cross-bin quantities (the GBDT cross-check, the validity gate, the report), and a score of +inf ties and ranks above every finite score.
- Options (author decides; nothing changed, and nothing downstream runs until then):
  1. Keep the +inf scores as computed (they rank first). Report the count per cell. Nothing in the gated <21 bin is interpreted.
  2. Exclude <21-bin rows from every bound-derived pooled quantity, consistent with the bin being GATED.
  3. Give the cells where log p(f|cont) = −inf a finite upper limit based on the bank size, and report it as a lower bound on the LR.
- Recommendation: 2 for anything pooled, plus 1 for the per-bin listing (count and fraction shown as GATED). It treats the bin the same way §4.5 already does.

- **Post-fix count (2026-11-13, job 52207837, re-score 51684154/51684156 with the NaN-ESS top-up fix):** Set C +inf persists: 151,774 (bank 1) / 151,704 (bank 2) of 200,000 GCs in bin <21 (76%), down from 154,216 / 154,461. No other non-finite Set C scores. The 4× top-up does not remove the zero-support problem.
- **Author decision (2026-11-13, in session): option 2.** Rows in the <21 bin are excluded from every pooled quantity derived from the bound (GBDT cross-check, validity gate, pooled report figures), consistent with the bin being GATED (CRITERIA §4.5). Per-bin output still lists the <21 bin as GATED. Nothing has been implemented yet; the downstream code that pools scores (cross-check, gate) is still to be written and will apply this.

## P18. Sanity test (iv), near-zero noise, has no comparison quantity or pass rule (raised 2026-11-20, while writing Step 5; fiducial bound, cross-check and gate results seen, no method or verdict results exist)
- CRITERIA §7 (iv): "at near-zero noise the bound approaches the noise-free separability of the templates". PLAN §3 gives the setup (depth +10 mag, floor 1e-4 mag, 1-NN estimate from 1e6 noise-free draws per class) but not (a) which quantity is compared, (b) which feature sets, or (c) what counts as "approaches". A gating test needs a pass rule fixed before it runs.
- **Implementation constraint.** The 0.01 mag floor is a module constant (`noise.KAPPA`) baked into `bound.Likelihood` and the sample builders. Running at 1e-4 needs a floor parameter in core `gccap/`. Changing core code while the 64 bound jobs are queued means those jobs, and the analysis's "never mix gccap commits" check, see a different core.
- **Numerical concern.** At a 1e-4 mag floor and +10 mag depth the Set C noise kernel is ~1e-4 mag wide, so a 1e6-latent bank has effective sample size ≈ 1 almost everywhere. The MC bound would be dominated by Monte Carlo error. This is the same mechanism under investigation for sanity (iii) (diag_C 53124507), in extreme form. Set A integrates over magnitude but is still narrow in the 5 colors.
- Options (author decides; nothing implemented):
  1. **Define and run it.** Quantity: precision at c ∈ {0.3, 0.5, 0.7} per bin. Noise-free reference: a 1-NN likelihood-ratio score (ratio of distances to the nearest GC and nearest contaminant among 1e6 noise-free draws per class, Set A colors) evaluated on held-out noise-free draws. Pass: |P_bound,A(near-zero noise) − P_NN| ≤ 0.02 in every non-gated cell (the same tolerance as the validity gate). Add a floor parameter (default unchanged) to core `gccap/` only **after** all bound jobs finish, and run (iv) as its own config.
  2. As 1, but compare only the ordering (bound ≥ P_NN − 0.02), since a finite-bank bound can only be expected to be no worse than an NN estimate, not equal to it.
  3. Report (iv) as **NOT RUN** with this entry as the reason. Then CRITERIA §7 withholds all verdicts.
- Recommendation: 1, decided now, before any (iv) output exists. Its numerical feasibility depends on the diag_C result, so decide after that if preferred.
- **Author decision (2026-11-20, in session): option 1, decided before any (iv) output exists.** Quantity: precision at c ∈ {0.3, 0.5, 0.7} per bin. Reference: a 1-NN likelihood-ratio score (distance to the nearest contaminant ÷ distance to the nearest GC among 1e6 noise-free draws per class, Set A colors) on held-out noise-free draws. Pass: |P_bound,A(depth +10, floor 1e-4) − P_NN| ≤ 0.02 in every non-gated cell. The floor parameter (default unchanged at 0.01 mag) is added to core `gccap/` only after all 64 bound jobs have finished, and (iv) runs as its own config. Seen before the decision: fiducial bound, cross-check and gate results, and the dev sanity (iii) result; no (iv), method or verdict results. Whether this belongs in AMENDMENTS.md (CRITERIA §9.3) is the author's call.
