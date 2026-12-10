# gc-cap: Do LSST colors cap globular-cluster selection?

A pre-registered simulation study. How well can extragalactic globular clusters (GCs) be separated from contaminants (background galaxies and foreground Milky Way stars) using only LSST *ugrizy* photometry? And how close do standard machine-learning selectors get to that limit?

The study estimates a Monte Carlo likelihood-ratio **bound**: the precision of the Bayes-optimal classifier at fixed completeness, per observed *i*-band magnitude bin and feature set. Nine methods (M0–M8: random forests, MLP, PCA/autoencoder + RF, gradient-boosted trees, extreme deconvolution, LDA + GBDT) are then compared against the bound. The design is the fiducial configuration plus one-at-a-time variations (depth, metallicity spread, SSP library, photo-z, contaminant ratio, luminosity-function slope), three corners, and a stellar-contamination arm (TRILEGAL).

## Pre-registration

The design, thresholds and verdict rules were frozen before any simulation code was written.

| File | Role |
|---|---|
| `CRITERIA.md` | Frozen design. sha256 `2e50e070598483057f07ee1f2a79bdc780be0324f331cd862f073311285fae11`, checked by every job. Never edited. |
| `AMENDMENTS.md` | Accepted amendments (A1 SSP libraries, A2 catalog inclusion, A3 draw caps). |
| `AMENDMENTS_PROPOSED.md` | Proposed changes and the author's decisions on them. |
| `PLAN.md` | Implementation plan. Every choice CRITERIA leaves open is decided here. |
| `RUN_LOG.md` | Every job, failure, fix and decision, in order. |
| `DATA_LOG.md` | Every network fetch: URL, date, version or checksum, purpose. |

All randomness derives from root seed `20261029` through a `SeedSequence` tree keyed by (config, role, replicate). Pilot runs use a separate subtree and never adjust the design.

## Layout

```
gccap/     simulator (FSPS grids, populations, LSST noise, features), bound, methods, metrics, verdicts, report
scripts/   job entry points; scripts/slurm/ holds the Sherlock batch scripts
tests/     pytest suite, including the required pre-registered tests
results/   outputs (git-ignored, large)
ext/       FSPS source/data and LSST throughputs (git-ignored; see HANDOFF.md §3 to rebuild)
```

## Environment

All production runs use Stanford's Sherlock cluster (A100 GPUs for the bound). There are two Python 3.11 environments, one per SSP library: MIST + MILES (fiducial) and Padova + C3K_LR. Each builds python-fsps 0.5.0 against FSPS commit `b6600ff`. Locks are in `requirements.sherlock.{fiducial,padova}.lock`. `HANDOFF.md` gives step-by-step rebuild instructions.

## Status (2026-12-10)

| Step | Status |
|---|---|
| Simulator + required tests | Done |
| Test sets, all 17 configs | Done |
| Fiducial bound + validity gate | Done; gate passed |
| Production bound, other 16 configs | Running (60 of 64 jobs done) |
| Methods M0–M8 | Code and pilots done; production NOT RUN |
| Report and verdicts | Code written; NOT RUN |

No verdicts exist yet. `REPORT.md` will be generated from the saved results by `gccap/report.py`. It will list every GATED and NOT RUN item explicitly.
