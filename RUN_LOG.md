# RUN_LOG.md

## 2026-10-29 — Step 0 preflight (no compute run)

### CRITERIA.md commit status: NOT COMMITTED
- `/Users/anaennis/Documents/gc-cap` is not a git repository. `CRITERIA.md` has no commit hash.
- Its own header says "DRAFT until committed", and [FILL] items must be filled before the commit.
- **No compute may run.** I did not initialise git or commit, because committing would freeze a file that still has unfilled [FILL] items.

### Unfilled [FILL] items (all 8 remain)
1. §4.1 Filters: LSST ugrizy throughput source URL, version/commit and date.
2. §4.1 Depths: DR1-like 5σ depths per band, with source and date. The declared fallback is the two presets from Table 3 of arXiv:2512.17644v2. Either way, the paper or the depth source must be fetched and logged.
3. §4.2 GC [Fe/H]: confirm or fill the bimodal parameters against a published Fornax GC color distribution, and log the source.
4. §4.3 Galaxy priors table (tau, age, metallicity, dust) with sources.
5. §4.3 Galaxy p(z), fiducial (and §5 alternative), with sources.
6. §4.3 Number-count slope: value and source.
7. §5 Second SSP library (the choice).
8. §5 Number-count slope alternative value.

Related item that is not marked [FILL]: M0 says "hyperparameter search as in the paper's description". That needs the paper's text, which means a logged fetch.

### Environment check
| Item | Result |
|---|---|
| OS / arch | macOS (Darwin 25.6.0), arm64 |
| CPU | Apple M2, 8 cores |
| RAM | 16 GB |
| GPU | Apple M2 integrated, 10-core, Metal 4. No CUDA. PyTorch is not installed, so MPS is unverified. |
| Disk free | **35 GiB** (volume 92% full) |
| Python | `/usr/bin/python3` 3.9.6 (system). `/opt/homebrew/bin/python3` 3.11.3. python3.10 is also present. `uv` is available. |
| Installed pkgs (system py) | numpy 1.26.4, matplotlib 3.9.4. **Missing:** scipy, scikit-learn, xgboost, lightgbm, torch, jax, pandas, astroML, sedpy, speclite, extreme_deconvolution |
| python-fsps | **NOT INSTALLED** |
| SPS_HOME | **UNSET**. No FSPS source tree found in `~/fsps` or `~/src/fsps`. |
| Compilers | gfortran (Homebrew GCC 13.1.0), gcc, cmake are present. A python-fsps build is feasible. |

Nothing has been installed yet. Installing python-fsps needs network fetches: the FSPS source repo (sets `SPS_HOME`) and the python-fsps package. Each fetch will be logged in `DATA_LOG.md` before I use it.

### Second SSP library
I fetched nothing for this check. It is based on my knowledge of FSPS packaging and has not been verified against current docs.
- **FSPS with Padova isochrones + BaSeL spectra** (the fallback CRITERIA declares): these data files ship in the FSPS source repo. python-fsps has to be **rebuilt** with the compile flags switched (MIST→Padova, MILES→BaSeL), which means two separate builds or environments. Expected to be obtainable once the FSPS repo is fetched.
- **BC03**: needs a separate download from the authors' distribution site. I have not checked whether it is reachable.
- Status: **none obtained yet.** I'll log it when one is fetched.

### Result
STOPPED at Step 0: CRITERIA.md is uncommitted and 8 [FILL] items are unfilled. I also wrote design concerns to `AMENDMENTS_PROPOSED.md` for the author to decide on.

## 2026-10-29 — [FILL] items filled (still no compute)
- At the author's explicit request, Claude edited CRITERIA.md before the freeze. The edits fill all 8 [FILL] items and apply decisions P1–P11 (see AMENDMENTS_PROPOSED.md, "Resolution status"). Sources are in DATA_LOG.md #1–#11.
- No [FILL] markers remain.
- Thresholds are unchanged: 0.02, 0.8, 20,000 GCs, 100 FPs, c ∈ {0.3, 0.5, 0.7}, 1000 bootstraps.
- **Status: waiting for the author to `git init` and commit. The CRITERIA.md commit hash will be recorded here.**

## 2026-10-29 — CRITERIA.md frozen
- Commit: **bd254bab8548038ad89a93c67b110d5cbcf4269e** ("Freeze CRITERIA.md (Phase 1 pre-registration)", 2026-10-29 13:30:20 -0700). Pushed by the author to git@github.com:anaennis/gc-cap.git.
- CRITERIA.md git blob: `ff5b3abcdcf15675f05836efd577e23372fbb205`. sha256: `2e50e070598483057f07ee1f2a79bdc780be0324f331cd862f073311285fae11`.
- Every later run re-checks this sha256 before computing and refuses to run if it differs.

## 2026-10-29 — Environment setup
- `.venv` (uv, Python 3.11.3): numpy 2.4.6, scipy 1.17.1, scikit-learn 1.9.1, lightgbm 4.7.0, torch 2.15.0 (MPS available: True), pandas 3.1.0, pyarrow 26.0.0, matplotlib 3.11.2, pytest 9.2.0. Full pins are in `requirements.lock`. Packages come from PyPI via uv.
- FSPS source cloned to `ext/fsps` (DATA_LOG #12), which will be `SPS_HOME`. Disk free after the clone: ~30 GiB.
- python-fsps is **not yet installed**. Its build flags depend on the SSP-library decision (AMENDMENTS_PROPOSED P12). **BLOCKED on author.**

## 2026-10-29 — python-fsps builds (AMENDMENTS.md A1)
- Wrapper: python-fsps 0.5.0 sdist (DATA_LOG #13). Its bundled FSPS source (`05b5e55`) was **replaced by the FSPS `b6600ff` src/** (identical except the C3K nzinit 11→13 fix; DATA_LOG #15), so code and `SPS_HOME` data match.
- Build env: `SDKROOT=$(xcrun --show-sdk-path)` was required (Homebrew gfortran 13.1 linker error "library 'System' not found" otherwise). `SPS_HOME=/Users/anaennis/Documents/gc-cap/ext/fsps`.
- `.venv`: `FFLAGS="-DMIST=1 -DC3K_LR=0 -DMILES=1"`. sp.libraries = (mist, miles, DL07). Wavelengths 91 Å–1e8 Å, 5994 points. Isochrone Z grid: 13 values, 5.85e-5–0.0585.
- `.venv-padova`: `FFLAGS="-DMIST=0 -DPADOVA=1 -DC3K_LR=1 -DMILES=0"`; same Python deps as `requirements.lock`. sp.libraries = (pdva, c3k_lr, DL07). Wavelengths 100 Å–1e8 Å, 1936 points. Isochrone Z grid: 22 values, 2e-4–0.03.
- Smoke test (not a simulation): an old SSP and a delayed-tau + Calzetti + nebular spectrum at z = 0.5 return finite spectra in both builds. **Nebular emission is available** (§4.3).
- Throughputs v1.9.2 sha256: total_g.dat=f8935b3a5514e436aea45895369f568bfcc57a682852b0abe3292fd754a7094f total_i.dat=ed05e3432509322d8cfb60ee4baf6b8bf1c08fa5a0f011ffee22838c325a9985 total_r.dat=7c2e6d39c57b8d36f664caf1087320af76cd098c382ccb5214e2830096f9a311 total_u.dat=d8fb220fed913551eb1ae5744a49e145d62aa2fd97786b515f30d20e13223b37 total_y.dat=f10cc09307ef535c323d9af473b4c4c8dc5905cbf50f91eea1a07cbb38008a20 total_z.dat=66f6a80ace390130e444eabaa59bb9837bbfed6b57af299b6c2cf27a53230c52 

## 2026-10-29 — Hand-off to Sherlock
- Author decision: Steps 2–5 (grids, simulator, tests, bound, methods, report) all run on Stanford Sherlock. Every production result comes from that one platform. The laptop python-fsps builds above were smoke-tested only and are not used for any result.
- No simulation code written and no results produced on the laptop.
- Added `HANDOFF.md` (rebuild procedure + acceptance check), `CLAUDE.md`, and `PHASE1_PROMPT.md` (author's original instructions, verbatim). PLAN §3 device wording updated (CUDA on Sherlock); this is an implementation detail and changes no design choice.

## 2026-10-29 — Sherlock: storage layout
- Author decision: `ext/` and `results/` live in the repo on `$SCRATCH` (`$SCRATCH/gc-cap`). The work will finish within 90 days; results are logged elsewhere afterwards and the scratch copy deleted. The author accepts that scratch is unbacked-up and purged.
- Python venvs go in `$HOME` (Sherlock does not allow environments on `$SCRATCH`). `$HOME` had ~5.5 GB free at this time; `$GROUP_HOME` was 99% full; no `$OAK`.
- Fetches and builds run in Slurm jobs (`scripts/slurm/`), not on the login node.

## 2026-10-29 — Sherlock: Python version
- Author decision: use the Sherlock module `python/3.12.1` (not 3.11). No results were produced on the laptop, so nothing has to match it. Toolchain modules: gcc/14.2.0, cmake/3.31.4. Venvs: stdlib `venv` + pip, no uv.
- To fit `$HOME` (~5.5 GB free), torch is installed only in the fiducial venv. `.venv-padova` only builds the second SSP grid and gets the lock minus torch and its dependencies. Each venv's pins are written to `requirements.sherlock.<name>.lock`.
- Build job 50193601 (`scripts/slurm/build_env.sbatch`), which runs after fetch job 50193512 succeeds.

## 2026-10-30 — Sherlock: jobs moved to kipac
- Author decision: run on the `kipac` partition instead of `normal`. Jobs 50193512/50193601 had been pending on priority in `normal` for about 23 h and never ran, so they were cancelled.
- Resubmitted: fetch job 50322152, then build job 50322154 (afterok:50322152). Both are in `kipac`.

## 2026-10-30 — Sherlock: fetch job failure and resubmit
- Fetch job 50322152 failed after 10 s (exit 129). The compute node's system git is 1.8.3.1, which has no `git -C` option. Build job 50322154 was cancelled because its dependency failed. Nothing was fetched.
- Fix: both job scripts now load `ml system git/2.45.1`. Resubmitted fetch job 50323266, then build job 50323269 (afterok:50323266), both in kipac.
2026-10-30T10:46:11-0700 fetch_ext job 50323266 on sh02-03n45.int: done (see logs/fetch_ext_50323266.out)

## 2026-10-30 — Sherlock: build job failure and resubmit
- Build job 50323269 failed after 27 s: pip found no `torch==2.15.0` for Python 3.12 on this platform (newest available 2.6.0; newer wheels need a newer glibc than the cluster's). python-fsps was never built. The libfsps/src swap check had passed.
- Fix (HANDOFF §3.5, closest available Linux version): torch pinned to **2.6.0** (default PyPI wheel, CUDA 12.4). The driver on the production GPU type must be confirmed to support CUDA 12.4 before production runs (HANDOFF §3.7).
- Also: modules now load gcc/14.2.0 before python/3.12.1 (Lmod dependency warning).
- Resubmitted as build job 50325934 (kipac).

## 2026-10-30 — Sherlock env build: laptop lock dropped
- Build jobs 50323269 and 50325934 FAILED. pip had no glibc-2.17 wheels for numpy 2.4.6 / pandas 3.1.0, so it fell back to compiling them from source, and the system assembler rejected `endbr64`.
- Author decision (2026-10-30): nothing was ever run in the laptop environment, so ignore `requirements.lock`. Install unpinned with `--only-binary=:all:` on python/3.12.1. There is no 3.11 module, so this departs from HANDOFF §3.1. The exact Sherlock versions are recorded in `requirements.sherlock.{fiducial,padova}.lock`. Also install fsps with `--no-build-isolation`.
2026-10-30T12:27:05-0700 build_env job 50338921 on sh02-03n48.int: done (see logs/build_env_50338921.out)

## 2026-10-30 — Sherlock env build accepted
- Build job 50332340 FAILED: fsps metadata needs `setuptools_scm` under `--no-build-isolation`. Added `setuptools setuptools_scm` to the wheel install; resubmitted as 50338921.
- Build job 50338921 (sh02-03n48) passed the HANDOFF §3.6 acceptance check, matching the laptop exactly: `.venv` libraries (mist, miles, DL07), 5994 wavelengths 91 Å–1e8 Å, 13 Z 5.85e-5–0.0585; `.venv-padova` (pdva, c3k_lr, DL07), 1936 wavelengths 100 Å–1e8 Å, 22 Z 2e-4–0.03; nebular emission finite in both. **Nebular emission is available in both builds** (CRITERIA §4.3).
- Fiducial venv torch: Sherlock module py-pytorch/2.4.1_py312 (reports `2.4.0a0`, CUDA 12.6), numpy 1.26.3. Jobs using `.venv` must `ml math py-pytorch/2.4.1_py312`.
- **Platform decision (author, 2026-10-29):** Steps 2–5, including both grid builds, run on Sherlock; every production result comes from this one platform.
- **Device (HANDOFF §4):** PLAN §3 "torch on MPS" means CUDA on Sherlock. Implementation detail, not a design change. Code is device-agnostic (cuda → mps → cpu).

## 2026-10-30 — Step 2 started: simulator modules
- Wrote `gccap/` frozen, seeds, photometry, grids, population, noise, features, sample, metrics, plus `tests/`. Device: grids and sampling are numpy (CPU); torch/CUDA enters with the bound (Step 3).
- Implementation choices made before any grid was built (not design changes; recorded so they can't drift):
  - Grids store dm_b = m_b − m_i and interpolate multilinearly in dm (magnitudes). Galaxy axes (log Z, log τ, log age, A_V, z) with PLAN §2 nodes; **A_V nodes: 9, step 0.25 mag** (PLAN leaves the count open). GC axes ([Fe/H] −3.0…+0.5 step 0.05, FSPS native log-age nodes 9.9–10.2).
  - Calzetti (`dust_type=2`) and Madau IGM are line-for-line ports of FSPS `attn_curve.f90` and `igm_absorb.f90` at `b6600ff`. IGM is applied on the rest grid before redshifting (FSPS order), and only for z > 0.
  - Bands fluxes whose ratio to i falls below 1e-16 (IGM-blanked u at high z) are floored at dm = 40; such sources fail A2 anyway.
  - GC SSPs: `add_neb_emission=False` (old SSPs; CRITERIA §4.3 nebular applies to galaxies).
  - Class ratio 1:34 (and 1:2.6) applied to true i < 24 on the pre-cut populations (A2), via N_gal_pop = 34 · Φ_GCLF(24) / F_counts(24) per GC draw.
- **GC noise-free color plausibility bounds, declared before any grid exists** (required test; reported, never used to adjust anything): u−g 0.7–2.2, g−r 0.2–1.0, r−i 0.0–0.6, i−z −0.2–0.5, z−y −0.3–0.4.
- AMENDMENTS_PROPOSED P14: §4.4 per-bin quotas need a draw cap for bins the A2 cut empties. Production test sets wait for the author's decision.
2026-10-30T13:10:26-0700 build_grids job 50347665 (padova_c3k) on sh04-11n16.int: done (see logs/build_grids_gccap-grids-padova_c3k_50347665.out)

## 2026-10-30 — Step 2 grids and tests (STOPPED: required test fails, see AMENDMENTS_PROPOSED P15)
- Grid jobs 50347664 (mist_miles) and 50347665 (padova_c3k), kipac, commit abd5515. GC grids (71 [Fe/H] × 7 / 6 ages); galaxy grids (18 × 25 × 60 × 9 × 401 × 6), each about 2.3 GB float32.
- Fidelity, padova_c3k (2,000 prior draws per class vs direct FSPS; reported, not tuned): GC |Δcolor| max 0.0039 / p99 0.0020 mag (u−g, worst); galaxy median ≤ 0.0006, p99 u−g 0.041, g−r 0.020, r−i 0.009, i−z 0.005, z−y 0.005; max u−g 0.079, g−r 0.068. Full numbers in `results/grids/padova_c3k_fidelity.json`. mist_miles fidelity: still running at time of writing.
- Test job 50347062: 14 passed, 1 failed (`test_igm`: my unchecked guess "transmission < 0.2 below 900 Å at z = 3"; Madau gives ≈ 0.22. Test replaced by a Lyman-limit drop check, commit after abd5515; the IGM code was not changed).
- Test job 50351936: 16 passed (incl. required **reproducibility from seed** and **shuffled-label null**), 1 skipped (required **bound non-decreasing with depth: NOT RUN**, needs bound.py), **1 failed: required GC noise-free color range, padova_c3k** (u−g max 2.58 > declared 2.2). mist_miles passed at σ = 0.3 and 0.45. Cause and options in AMENDMENTS_PROPOSED P15. **Step 2 is stopped pending the author** (HANDOFF §8).

## 2026-10-30 13:47:53 -0700 — Author decisions on P14, P15
- P14 → **AMENDMENTS A3**: draw caps 5e7 GC / 5e8 per contaminant class per configuration (`frozen.GC_DRAW_CAP`, `frozen.CONT_DRAW_CAP`).
- P15 → option 1: F4 unchanged. Required GC color test result stands: **mist_miles PASS, padova_c3k FAIL (u−g max 2.58 > 2.2), cause documented**. The test is now marked xfail (strict) for padova_c3k with that reason, so it still runs and is still reported; it would flag if the result ever changed. Step 2 continues.
2026-10-30T13:53:21-0700 tests job 50357157 on sh02-03n58.int: see logs/tests_50357157.out

## 2026-10-30 — Production GPU type
- Author decision: every production GPU run uses **`-C GPU_SKU:A100_SXM4`** in `owners` (most common modern type there: 35 nodes; full float64). Jobs are preemptible, so they must be restartable. Confirmed by gpu_check job below.

## 2026-10-30 — End of Sherlock session 1
- Step 3 started: `gccap/bound.py` (commit 69d6edc). Arm S bound raises NotImplementedError until the TRILEGAL bank exists.
- Jobs still open at session end: 50347664 (mist_miles fidelity, running), 50358339 (A100 gpu_check, pending), 50359220 (test suite incl. required depth test, A100, pending). Results not yet seen; see HANDOFF.md update box.
2026-10-30T15:14:43-0700 gpu_check job 50358339 on sh03-16n09.int: done (see logs/gpu_check_50358339.out)
2026-10-30T17:28:24-0700 build_grids job 50347664 (mist_miles) on sh04-11n16.int: done (see logs/build_grids_gccap-grids-mist_miles_50347664.out)

## 2026-11-02 — Sherlock session 2
- AGENTS.md re-read; CRITERIA sha256 OK.
- Fidelity, mist_miles (job 50347664, 2,000 prior draws per class vs direct FSPS; reported, not tuned): GC |Δcolor| max 0.0113 (u−g) / p99 ≤ 0.0014 / median ≤ 0.0003 mag; galaxy median ≤ 0.0007, p99 u−g 0.036, g−r 0.017, r−i 0.016, i−z 0.014, z−y 0.024; max u−g 0.128, g−r 0.078, r−i 0.065, i−z 0.063, z−y 0.056. No non-finite values. Full numbers in `results/grids/mist_miles_fidelity.json`.
- GPU check (job 50358339, sh03-16n09): NVIDIA A100-SXM4-80GB, driver 550.163.01, 81920 MiB, capability 8.0; torch sees it.
- Test suite (job 50359220, commit 267acee): 2 failed, 18 passed, 1 xfailed. Both failures are bugs, fixed:
  1. `test_logp_matches_brute_force`: the fixed 7σ i-flux window dropped dominant latents for objects poorly fitted by every in-window latent (e.g. −997.4 vs brute-force −920.4). The "< e^-24 lost" argument held only relative to the per-entry i term, not the total. Fix: `Likelihood.logp` bounds the pruned mass by log L + max(log_norm) − n_σ²/2 and recomputes any object whose in-window log p fails to exceed that by 16 nats, using the n_σ that guarantees it. Same quantity, now exact to < e^-16 relative.
  2. `test_bound_nondecreasing_with_depth` (required): crashed with IndexError in `metrics._operating` on an empty bin, before testing anything. Empty and sparse bins are expected (A2, CRITERIA §4.5). Fix: empty cells and resamples with no GCs return (nan, 0, 0); `bootstrap_precision` returns NaNs for empty cells. Added `test_precision_empty_cell`.
2026-11-03T07:19:17-0800 tests job 50800396 on sh03-18n07.int: see logs/tests_50800396.out

## 2026-11-03 — Sherlock session 3
- AGENTS.md re-read; CRITERIA sha256 OK.
- Test suite (job 50800396, sh03-18n07, commit 0444774): **21 passed, 1 xfailed** (padova_c3k GC u−g, strict-xfail per P15). All required tests pass: reproducibility from seed, shuffled-label null, noise-free GC color range (mist_miles PASS; padova_c3k FAIL as documented), **bound non-decreasing with depth PASS**. One RuntimeWarning (NaN in `Likelihood.window` for empty pilot cells; expected sparse/empty faint bins, cells with TP < 1,000 not checked). Step 2 complete.
- Throughput pilot submitted (`scripts/pilot_throughput.py`, fiducial, production bank sizes 1e6/4e6, seed keys (pilot_throughput, pilot, 41/42)); output to logs/ only.
2026-11-04T11:29:21-0800 fetch_trilegal job 51096604 on sh02-03n47.int: done (see logs/fetch_trilegal_51096604.out)

## 2026-11-04 — Sherlock session 4
- AGENTS.md re-read; CRITERIA sha256 OK. Pilot 50925527 still pending (owners); kipac has no GPU nodes, so it stays there.
- Arm S: TRILEGAL TLS fixed by supplying the missing ZeroSSL intermediate (DATA_LOG #22–24, no `-k`). Fetch job 51096604 submitted (DATA_LOG #25).
- GBDT cross-check (`gccap/xcheck.py`), implementation choices logged **before any run**: fixed params from PLAN §4 (num_leaves 255, lr 0.05, min_child_samples 100, feature_fraction 1.0), n_estimators ≤ 5000 (as M4–M6), early stopping 100 rounds on weighted binary logloss. **Validation set** (PLAN says only "separate"): built like the train set with seed key (config, train-N, replicate 1) and N_GC/10 GCs; the train set is replicate 0, the same set M4–M6 use. Bin is a categorical feature; LightGBM seed = int_seed of the train key. Scores are thresholded per bin on the shared test set.
- Cross-check pilot (`scripts/pilot_xcheck.py`, fiducial, seed keys (pilot_xcheck, pilot, 51/52/53)); logs/ only.
- Arm S star bank wired in (`population.load_star_bank`, checks the DATA_LOG #25 sha256; all 113,429 rows kept, resampled with replacement). Of these, 66.3% have i < 24, which gives 2.93 stars (pre-cut) per GC draw at the frozen 1:2.6 ratio for i < 24. `tests/test_star_bank.py` 2 passed (login node, < 1 s). The bound's arm-S path (`bound.make_banks`) now has the methods it calls; not run yet.
- Cross-check pilot 51097335 FAILED in 8 s: `ModuleNotFoundError: gccap` (job script lacked `PYTHONPATH="$PWD"`). Fixed; resubmitted below.
- **Author decision (2026-11-04), test-set contaminant sizing (CRITERIA §4.4):** the per-bin false-positive fraction at c = 0.7 is estimated with the **bound (Set C)** on a fiducial pilot test set (pilot seeds, never results/). Contaminants per bin = min(ceil(1,000 / q_lo), 5e6), with q_lo the 95% one-sided Poisson lower limit of the pilot FP fraction (conservative), and **the same per-bin sizes for every configuration**. Set C is used because it has the fewest false positives, so the sizes hold for A and B. `scripts/pilot_sizing.py` (seed keys (pilot_sizing, pilot, 61/62); 20,000 GCs and 500,000 contaminants per bin).
2026-11-04T12:08:13-0800 pilot_xcheck job 51098850 on sh04-11n14.int: done (see logs/pilot_xcheck_51098850.out)
2026-11-04T22:23:50-0800 pilot_throughput job 50925527 on sh03-14n15.int: see logs/pilot_throughput_50925527.json

## 2026-11-05 — Sherlock session 5
- CRITERIA sha256 OK.
- **Throughput pilot (job 50925527, sh03-14n15, NVIDIA A100-SXM4-40GB, commit 47abcff):** fiducial config, seed keys (pilot_throughput, pilot, 41/42); logs only (`logs/pilot_throughput_50925527.json`). Load grids 4.9 s; build test (1,438,903 objects) 227.4 s; make banks (1e6 / 4e6) 32.4 s. Set C: 100,000 objects in 60.9 s = 1,642 obj/s (1.42e9 latent pairs/s); fraction with ESS < 50: 0.086 (1e6 bank), 0.523 (4e6 bank). Set A: 2,000 objects in 25.0 s = 79.9 obj/s, all finite. Extrapolated per fiducial test set: 2M objects → Set C 0.34 h, Set A 7.0 h; 8M → Set C 1.35 h, Set A 27.8 h. Production Set A jobs must therefore be chunked and restartable (owners is preemptible). Timing does not change the design.
- **GBDT cross-check pilot (job 51098850, sh04-11n14, commit 47abcff):** fiducial, seed keys (pilot_xcheck, pilot, 51/52/53); logs only (`logs/pilot_xcheck_51098850_N1e4.json`, `_N1e6.json`). Train+val build 48 s (N_GC 1e4) / 1,029 s (1e6); test build ~165 s; fits 3–4 s (1e4) / 44–51 s (1e6). Best iterations at 1e6: A 400, B 325, C 315 (val logloss 0.0355 / 0.0340 / 0.0340). Precision at c = 0.7, N_GC = 1e6 (A / B / C): <21 0.9995 / 1.0 / 1.0; 21–22 0.960 / 0.960 / 0.960; 22–23 0.725 / 0.728 / 0.727; 23–24 0.096 / 0.099 / 0.099; 24–25 0.010 / 0.011 / 0.011; >25 empty (no objects, expected under A2). The 1e4 runs are lower in faint bins (e.g. C 22–23 0.700, 23–24 0.076). Pilot only, not a result; the pilot test set is too small for the FP gate in faint bins (e.g. 24–25 at c = 0.7 has 1,281 TP-weighted GCs).
- Sizing pilot job 51098851 (owners, A100) running since 2026-11-05 08:46.
2026-11-05T09:52:36-0800 pilot_sizing job 51098851 on sh03-14n15.int: see logs/pilot_sizing_51098851.json
- **Sizing pilot (job 51098851, sh03-14n15, NVIDIA A100-SXM4-40GB, commit 47abcff, 3,954 s):** fiducial, bound Set C, c = 0.7, seed keys (pilot_sizing, pilot, 61/62); logs only (`logs/pilot_sizing_51098851.json`). Per bin (<21 / 21–22 / 22–23 / 23–24 / 24–25 / >25): contaminants tested 8,408 / 500,000 / 500,000 / 500,000 / 85,483 / 0; FP 0 / 916 / 4,243 / 27,825 / 14,034 / 0; q 0 / 0.00183 / 0.00849 / 0.0557 / 0.164 / nan; q_lo95 0 / 0.00173 / 0.00827 / 0.0551 / 0.162 / 0. Resulting contaminants per bin = min(ceil(1000/q_lo), 5e6): **5,000,000 / 576,840 / 120,878 / 18,149 / 6,177 / 5,000,000**. Notes, not acted on: (1) <21 and >25 hit the cap because q_lo = 0 (<21 had FP = 0 of 8,408; >25 is empty, expected under A2); only 8,408 contaminants passed into <21 from 1e8 class-1 draws, so filling 5e6 there needs ~6e10 draws. (2) <21 and 24–25 fell short of the 500,000 pilot target (pool exhausted at 1e8 draws). (3) GCs were not capped at 20,000 per bin (457,071 / 767,459 / 692,054 / 130,214 / 3,195 / 0); doesn't affect q. (4) RuntimeWarning in `bound.py:121` from the empty >25 bin (known).
- **Production test sets:** `scripts/build_test.py` + `scripts/slurm/build_test.sbatch` (kipac CPU, one config per array task, restartable). Contaminants per bin = `F.TEST_CONT_PER_BIN` from sizing pilot 51098851; GC quota per §4.4; draw caps per A3 (bins short of quota keep their actual counts: <21 and >25 contaminants and >25 GCs are expected to stop at the caps). Seed keys **(config_id, test, 0)** for all 17 configs in `F.CONFIGS`. Smoke run first (role=pilot, caps 2e6, logs/test_smoke only), production array depends on it.
2026-11-05T10:28:47-0800 build_test job 51223018_0 (fiducial --smoke) on sh04-11n16.int: done (see logs/build_test_51223018_0.out)
2026-11-05T10:32:01-0800 build_test job 51223018_1 (lib_padova --smoke) on sh04-11n16.int: done (see logs/build_test_51223018_1.out)
2026-11-05T10:32:04-0800 build_test job 51223018_15 (arm_S --smoke) on sh04-11n16.int: done (see logs/build_test_51223018_15.out)
- **Test-set smoke (job 51223018, tasks 0/1/15, sh04-11n16, kipac CPU, commit 004cd0b, clean tree):** fiducial / lib_padova / arm_S, role=pilot, caps 2e6 draws; output in logs/test_smoke only. All three: CRITERIA OK, completed in 27–31 s, rows 894,820 / 918,760 / 1,532,098. GCs per bin (fiducial, <21…>25): 183,151 / 307,173 / 276,758 / 51,758 / 1,244 / 0. GCs overshoot the quota in bright bins because §4.4 asks for ≥ quota; this is by design. Galaxy contaminants kept: 161 / 21,226 / 33,466 / 18,149 (capped at target) / 1,734 / 0. Arm S stars kept: 536,836 / 64,929 / 28,611 / 6,371 / 153 / 0. Weights and seed keys are as designed. Expected at production caps, not acted on: <21 contaminants (~8e-5 per draw) and 24–25 / >25 GCs stop at the A3 draw caps. Production array 51223020 (afterok) released; pending (Priority).
2026-11-05T11:28:19-0800 build_test job 51223020_2 (feh_wide ) on sh04-14n13.int: done (see logs/build_test_51223020_2.out)
2026-11-05T11:29:27-0800 build_test job 51223020_0 (fiducial ) on sh03-03n51.int: done (see logs/build_test_51223020_0.out)
2026-11-05T11:37:34-0800 build_test job 51223020_14 (corner_c ) on sh04-11n16.int: done (see logs/build_test_51223020_14.out)
2026-11-05T11:39:01-0800 build_test job 51223020_3 (pz_alt ) on sh03-03n60.int: done (see logs/build_test_51223020_3.out)
2026-11-05T11:39:09-0800 build_test job 51223020_4 (ratio_10 ) on sh03-04n12.int: done (see logs/build_test_51223020_4.out)
2026-11-05T11:40:05-0800 build_test job 51223020_8 (depth_p0.5 ) on sh04-11n13.int: done (see logs/build_test_51223020_8.out)
2026-11-05T11:40:28-0800 build_test job 51223020_11 (slope_0.25 ) on sh04-11n15.int: done (see logs/build_test_51223020_11.out)
2026-11-05T11:41:20-0800 build_test job 51223020_12 (corner_a ) on sh04-11n15.int: done (see logs/build_test_51223020_12.out)
2026-11-05T11:41:59-0800 build_test job 51223020_7 (depth_m0.5 ) on sh04-14n16.int: done (see logs/build_test_51223020_7.out)
2026-11-05T11:49:01-0800 build_test job 51223020_9 (depth_p1.0 ) on sh04-11n13.int: done (see logs/build_test_51223020_9.out)
2026-11-05T11:50:17-0800 build_test job 51223020_10 (depth_C10 ) on sh04-11n14.int: done (see logs/build_test_51223020_10.out)
2026-11-05T11:50:52-0800 build_test job 51223020_5 (ratio_100 ) on sh04-13n16.int: done (see logs/build_test_51223020_5.out)
2026-11-05T11:52:39-0800 build_test job 51223020_1 (lib_padova ) on sh04-13n16.int: done (see logs/build_test_51223020_1.out)
2026-11-05T11:52:54-0800 build_test job 51223020_15 (arm_S ) on sh04-11n16.int: done (see logs/build_test_51223020_15.out)
2026-11-05T11:56:26-0800 build_test job 51223020_6 (depth_m1.0 ) on sh04-13n16.int: done (see logs/build_test_51223020_6.out)
2026-11-05T11:56:26-0800 build_test job 51223020_13 (corner_b ) on sh04-11n15.int: done (see logs/build_test_51223020_13.out)
2026-11-05T12:04:36-0800 build_test job 51223020_16 (paper_depth ) on sh04-11n16.int: done (see logs/build_test_51223020_16.out)
- **Production test sets (array 51223020, tasks 0–16, kipac CPU, commit 44e884d, clean tree):** all 17 COMPLETED (exit 0), CRITERIA OK in every task, no errors or warnings in the logs. Wall time 39–66 min per task; 20 GB total in `results/test/`. Every config hit the A3 draw caps (5e7 GC draws, 5e8 class-1 draws). Galaxy contaminants reached the sizing-pilot targets (576,840 / 120,878 / 18,149 / 6,177) in 21–22 … 24–25 wherever those bins are populated. Shortfalls, expected under A3 and A2 and not acted on: **<21 contaminants** are 19,114–85,897 against the 5e6 target in every config. **>25** is empty (0 GCs, 0 contaminants) in all configs except depth_p1.0 / corner_c (GC 17,879 / 18,057, contaminants 871,152 / 871,264), depth_C10 (73,586 / 5e6) and paper_depth (1,188 / 73,300). **24–25** is empty in depth_m1.0, depth_m0.5 and corner_b. **24–25 GCs** are 30,905–32,971 at SV depth. These GC counts are pre-weighting, so the TP-weighted quota still has to be checked downstream. Arm S stars (cls2) per bin: 5,000,000 (capped) / 576,840 / 120,878 / 18,149 / 6,177 / 0. Rows per config: 10.7M (corner_b) to 34.2M (depth_p1.0).
- **Open issues before the production bound (found 2026-11-05, nothing run):**
  1. **Cost.** The test sets have 10.7M–34.2M rows (~400M total). The pilot extrapolation assumed 2–8M. The extra rows are GCs above the quota (§4.4 says "≥", so they were kept). Throughput from pilot 50925527, with two banks per config: Set C ≈ 21M/1,642 obj/s × 2 ≈ 7 GPU-h for fiducial and ≈ 135 GPU-h over all 17 configs. Set A ≈ 21M/80 obj/s × 2 ≈ 146 GPU-h for fiducial and ≈ 2,800 GPU-h over all configs. Both are before the ESS top-up below. Timing does not change the design. Using fewer test rows (e.g. subsampling GCs to the quota with a fixed seed) would be a design decision for the author.
  2. **ESS top-up is not implemented.** PLAN §3 says objects with ESS < 50 trigger a 4× bank top-up. `gccap/bound.py` records ESS but does not top up. In pilot 50925527, 52% of objects had cont-bank ESS < 50, so the top-up has to be written before production, and it adds cost.
- **Author decision (2026-11-05): subsample test GCs to quota** (P16). Seed key (config_id, test, 1); GC weight n_b/quota in subsampled bins. `scripts/subsample_test.py`, array job `scripts/slurm/subsample_test.sbatch`.
- **ESS top-up implemented** (PLAN §3): `bound.TopUp` recomputes objects with ESS < 50 against a 4× bank (base latents + 3× fresh latents, equal per-latent weight). Fresh latents use seed key (config_id, latent-bank-k, 1); the base bank is (config_id, latent-bank-k, 0). Top-up counts are recorded per chunk. Unit test `test_topup_bank_weights_and_recompute` passed (login node, CPU, 10 s).
- **Production bound driver:** `scripts/run_bound.py` + `scripts/slurm/run_bound.sbatch` (owners, A100_SXM4, --requeue). One job per (config, set ∈ {C, A}, bank ∈ {1, 2}). Chunks of 100k (C) / 10k (A) rows go to `results/scores/{cid}/{set}_bank{k}/`; jobs resume from existing chunks. Set B is not scored (= C, PLAN F7). Plan: fiducial first (C1, C2; A1/A2 afterok C1), then the GBDT cross-check and validity gate, then the other configs.
- Submitted 2026-11-05: subsample array 51246203 (kipac); fiducial bound C1 51246207, C2 51246210 (afterok 51246203_0), A1 51246213, A2 51246216 (afterok 51246207) on owners A100_SXM4.
2026-11-05T14:03:31-0800 subsample_test job 51246203_6 (depth_m1.0) on sh04-14n13.int: done (see logs/subsample_test_51246203_6.out)
2026-11-05T14:03:32-0800 subsample_test job 51246203_7 (depth_m0.5) on sh04-14n13.int: done (see logs/subsample_test_51246203_7.out)
2026-11-05T14:03:33-0800 subsample_test job 51246203_10 (depth_C10) on sh04-14n13.int: done (see logs/subsample_test_51246203_10.out)
2026-11-05T14:03:34-0800 subsample_test job 51246203_2 (feh_wide) on sh04-12n13.int: done (see logs/subsample_test_51246203_2.out)
2026-11-05T14:03:34-0800 subsample_test job 51246203_4 (ratio_10) on sh04-12n13.int: done (see logs/subsample_test_51246203_4.out)
2026-11-05T14:03:34-0800 subsample_test job 51246203_5 (ratio_100) on sh04-12n13.int: done (see logs/subsample_test_51246203_5.out)
2026-11-05T14:03:34-0800 subsample_test job 51246203_11 (slope_0.25) on sh04-14n14.int: done (see logs/subsample_test_51246203_11.out)
2026-11-05T14:03:34-0800 subsample_test job 51246203_1 (lib_padova) on sh04-12n13.int: done (see logs/subsample_test_51246203_1.out)
2026-11-05T14:03:35-0800 subsample_test job 51246203_12 (corner_a) on sh04-14n14.int: done (see logs/subsample_test_51246203_12.out)
2026-11-05T14:03:35-0800 subsample_test job 51246203_8 (depth_p0.5) on sh04-14n13.int: done (see logs/subsample_test_51246203_8.out)
2026-11-05T14:03:35-0800 subsample_test job 51246203_3 (pz_alt) on sh04-12n13.int: done (see logs/subsample_test_51246203_3.out)
2026-11-05T14:03:37-0800 subsample_test job 51246203_0 (fiducial) on sh04-11n14.int: done (see logs/subsample_test_51246203_0.out)
2026-11-05T14:03:38-0800 subsample_test job 51246203_9 (depth_p1.0) on sh04-14n13.int: done (see logs/subsample_test_51246203_9.out)
2026-11-05T14:07:57-0800 subsample_test job 51246203_13 (corner_b) on sh03-03n60.int: done (see logs/subsample_test_51246203_13.out)
2026-11-05T14:07:59-0800 subsample_test job 51246203_16 (paper_depth) on sh03-03n60.int: done (see logs/subsample_test_51246203_16.out)
2026-11-05T14:08:01-0800 subsample_test job 51246203_15 (arm_S) on sh03-03n60.int: done (see logs/subsample_test_51246203_15.out)
2026-11-05T14:08:01-0800 subsample_test job 51246203_14 (corner_c) on sh03-03n60.int: done (see logs/subsample_test_51246203_14.out)
- **Author decision (2026-11-06): production GPU widened to any A100** (`-C "GPU_SKU:A100_SXM4|GPU_SKU:A100_PCIE"`), replacing the single-SKU A100_SXM4 rule from session 1 (HANDOFF §3.7). Reason: shorter queue waits; the study is a feasibility test and does not need bit-identical results across nodes. Both variants are sm_80, so numeric differences are expected to be at the floating-point-rounding level, far below the 0.02 threshold. Each results header records the GPU model (`run_bound.py`, `nvidia-smi` in the log). Updated `scripts/slurm/run_bound.sbatch`, and changed the queued jobs 51246207/51246210/51246213/51246216 with `scontrol update`. No CRITERIA change.
2026-11-06T19:55:09-0800 run_bound job 51246207 (fiducial C 1) on sh03-14n11.int: done (see logs/run_bound_bound-fiducial-C-1_51246207.out)
2026-11-07T06:02:18-0800 run_bound job 51246210 (fiducial C 2) on sh03-14n11.int: done (see logs/run_bound_bound-fiducial-C-2_51246210.out)
2026-11-08T16:51:30-0800 run_bound job 51246216 (fiducial A 2) on sh03-16n07.int: done (see logs/run_bound_bound-fiducial-A-2_51246216.out)
2026-11-09T05:19:53-0800 run_bound job 51246213 (fiducial A 1) on sh03-15n16.int: done (see logs/run_bound_bound-fiducial-A-1_51246213.out)
- **Fiducial bound score check (2026-11-09, kipac CPU jobs 51681700, 51682270; scripts in `scripts/checks/`):** all 4 jobs COMPLETED, all chunks present (C 16/16, A 160/160 per bank). A1 51246213 was preempted on 11-08, requeued, and resumed (75 chunks left at restart). Non-finite scores:
  - **Set C:** +inf in 154,216 (bank 1) / 154,461 (bank 2) rows, all GCs in bin <21 (of 200,000): contaminant likelihood 0, ESS_cont NaN. → AMENDMENTS_PROPOSED P17.
  - **Set A:** NaN in the same 8 rows in both banks (7 GCs in bins 2–4, 1 class-1 row in bin 4). Cause, a bug: `score_A` integrated over the whole bin and masked nodes failing the A2 cut, but PLAN §3 integrates over bin ∩ A2 cut. These rows pass only in a slice narrower than the node spacing, so both integrals were 0 and 0 − 0 = NaN. The same masking mis-integrates every row whose cut limit falls inside its bin: **456,473 of 1,595,186 fiducial rows** (`count_cut_clipped.py`; 112 / 64,622 / 147,789 / 206,647 / 37,303 in <21 … 24–25). **All fiducial Set A scores (51246213, 51246216) are invalid** and will be re-scored.
  - **TopUp bug:** the `ess < 50` test is False for NaN, so zero-likelihood objects were never topped up. **Fiducial Set C scores (51246207, 51246210) are superseded** and will be re-scored.
  - Fixes: `bound.cut_mag_i` (exact per-band A2 flux threshold); Set A sub-intervals clipped to m_i ≤ m_cut; NaN ESS triggers top-up. New tests: `test_cut_mag_i_matches_passes_cut`, `test_score_A_finite_when_cut_passes_in_narrow_range`, NaN case added to `test_topup_bank_weights_and_recompute` (passed, kipac CPU 51682967/51683045). Full required suite to be rerun on GPU before any re-scoring. Old score dirs are kept until the author approves their removal.
- **Fiducial re-score submitted (2026-11-09, commit d8e886d):** old scores moved to `results/scores/fiducial_superseded_51246207-16/`; they are kept for an old-vs-new regression check (unchanged Set A rows with m_cut ≥ bin edge, and Set C rows not topped up, should match exactly) and then deleted (author, 2026-11-09). Jobs C1 51684154, C2 51684156, A1 51684158, A2 51684160 (owners, any A100), all afterok tests 51683274.
- **Tests job widened to any A100 (2026-11-10, author):** queued tests job 51683274 (which gates bound jobs 51684154/56/58/60) changed with `scontrol update` to `-C "GPU_SKU:A100_SXM4|GPU_SKU:A100_PCIE"`, matching the 2026-11-06 production decision; `scripts/slurm/tests.sbatch` updated the same way. Reason: it had been pending (Priority) in owners on SXM4 only. HANDOFF.md line 10 updated to reflect the 11-06 decision.
2026-11-11T20:25:07-0800 tests job 51683274 on sh03-16n01.int: see logs/tests_51683274.out
- **Tests 51683274 passed (2026-11-11, sh03-16n01, commit 9e874cc):** 26 passed, 1 xfailed (P15 strict-xfail, Padova GC u−g tail), 22:25 runtime. Required tests incl. `test_bound_nondecreasing_with_depth` pass; one RuntimeWarning (bound.py:123, 0/0 in an empty bin, NaN P as expected). Re-score jobs 51684154/56/58/60 dependency satisfied; pending (Priority) in owners as of 2026-11-12.
2026-11-12T14:16:48-0800 run_bound job 51684156 (fiducial C 2) on sh03-16n01.int: done (see logs/run_bound_bound-fiducial-C-2_51684156.out)
2026-11-12T14:25:08-0800 run_bound job 51684154 (fiducial C 1) on sh03-15n16.int: done (see logs/run_bound_bound-fiducial-C-1_51684154.out)
- **Fiducial Set C re-score check (2026-11-13, kipac CPU job 52207837, sh02-03n47, commit 0e7eb8b; `scripts/checks/regress_C.py`, `scripts/slurm/check_C.sbatch`, not yet committed because A2 51684160 has not started):** C1 51684154 and C2 51684156 complete, 16/16 chunks each, 1,595,186 rows. Non-finite: NaN 0, −inf 0; **+inf 151,774 (bank 1) / 151,704 (bank 2)**, all class 0 (GC) in bin <21, of 200,000 (before the fix: 154,216 / 154,461). Regression vs superseded scores, rows not topped up in the old run (both ESS ≥ 50): bank 1 634,405/634,405 exact; bank 2 634,696/634,697 exact, 1 row differs by 7.1e-15. Old bank 2 ran on A100-SXM4 (51246210), new on A100-PCIE (51684156); the difference is at rounding level, consistent with the 2026-11-06 any-A100 decision. Set A regression and deleting the superseded dir wait for A1 51684158 (running) and A2 51684160 (pending).
- **Author decision (2026-11-13): P17 option 2.** Exclude <21-bin rows from all pooled bound-derived quantities; the bin remains GATED in per-bin output. Unblocks the GBDT cross-check and validity gate for fiducial once Set A (51684158, 51684160) is done.
2026-11-13T15:12:59-0800 run_bound job 51684158 (fiducial A 1) on sh03-18n09.int: done (see logs/run_bound_bound-fiducial-A-1_51684158.out)
- **A1 51684158 COMPLETED (2026-11-13, 11:43:48). A2 51684160 FAILED (2026-11-16 check):** it was preempted twice; on restart 2 (sh03-18n09, 2026-11-13T10:14) the `run_bound.sbatch` dirty-tree guard refused to run because `scripts/checks/regress_C.py` and `scripts/slurm/check_C.sbatch` were uncommitted (dirty=2). This was the guard working as intended, not a code fault. 12/160 chunks were done (commit 0e7eb8b). `git diff d8e886d HEAD -- gccap` is empty (only `scripts/slurm/tests.sbatch` changed), so resuming at the new commit does not mix `gccap/` commits. Fix: committed the two check scripts and resubmitted A2, which resumes from the existing chunks.
- Resubmitted A2 as job **52535170** (owners, any A100), resuming from chunk 12.
2026-11-17T16:55:20-0800 run_bound job 52535170 (fiducial A 2) on sh03-18n09.int: done (see logs/run_bound_bound-fiducial-A-2_52535170.out)
- **Fiducial Set A re-score check (2026-11-18, kipac CPU 52835685 sh02-03n51 commit 7d7ef35; 52836126 sh02-03n56 commit 7120b4b; `scripts/checks/regress_A.py`, `scripts/slurm/check_A.sbatch`):** A1 51684158 and A2 51684160/52535170 have 160/160 chunks each, 1,595,186 rows. **Set A non-finite: 0 NaN, 0 inf in both banks** (score and both top-node ESS arrays; before the fix, 8 NaN). Set C counts are unchanged from 52207837 (+inf 151,774 / 151,704, all class 0 in <21 of 200,000). 52835685 FAILED at the regression step: the script's `PYTHONPATH=.` overwrote the module PYTHONPATH, so numpy was not found. Fixed and rerun as 52836126.
  - **Regression NOT exact.** Of the 1,138,713 rows with m_cut ≥ bin upper edge, whose quadrature d8e886d should not change: bank 1 has 1,008,485 exact and **130,228 mismatched**, max |diff| 1.29e-2; bank 2 has 1,042,895 exact and **95,818 mismatched**, max |diff| 2.67e-2. All mismatched rows are finite in both runs. Of these, 115,497 / 81,113 had old top-node ESS < 50 or NaN; the remaining **14,731 / 14,705** had old top-node ESS ≥ 50. Not yet explained. A candidate cause is the NaN-ESS TopUp fix acting at non-dominant quadrature nodes, which `ess_*_top_node` does not record. That would be a legitimate change, but it is unverified. The 14.7k rows and the size of the differences, comparable to the 0.02 threshold, need explaining before these scores are used.
  - **Superseded dir NOT deleted** (it is needed to diagnose this). The GBDT cross-check and validity gate for fiducial are still on hold.
- **Set A regression diagnostic submitted (2026-11-18, commit bbcc037; `scripts/checks/diag_A.py`, `scripts/slurm/diag_A.sbatch`):** jobs 52844111 (bank 1) and 52844112 (bank 2), owners, any A100. For sampled rows with m_cut ≥ bin edge, they re-score at the current commit under the pre-d8e886d TopUp rule (`ess < 50`) and the current rule (`~(ess >= 50)`). The samples are all ~14.7k unexplained mismatches, every 10th low-ESS mismatch, and every 100th exact match. Hypothesis: the old rule reproduces the old scores and the new rule the new ones, to rounding. Output goes to `results/diag/diag_A_fiducial_bank{1,2}.json`. Diagnostic only; no scores are replaced.
- **Production GBDT cross-check script (2026-11-18):** `scripts/run_xcheck.py` and `scripts/slurm/run_xcheck.sbatch` (kipac CPU). Per (config, N_GC): train/val sets from keys (config, train-N{N}, 0/1), fixed PLAN §4 hyperparameters, sets A/B/C, scored on `results/test_sub/{cid}.npz` (the bound's rows). Output `results/scores/{cid}/gbdt_{set}_N{N}.npz` plus the booster; restartable per set. The gate is evaluated separately (script not yet written). Smoke run submitted as 52844908 (N_GC 1e4, role=pilot keys 71/72, every 100th test row, `logs/xcheck_smoke/` only). Production submission waits for the diag_A result (52844111/2).
2026-11-18T12:15:45-0800 run_xcheck job 52844908 (fiducial 1e4 --smoke) on sh02-03n51.int: done (see logs/run_xcheck_xcheck-smoke_52844908.out)
2026-11-19T07:01:31-0800 diag_A job 52844111 (fiducial results/scores/fiducial_superseded_51246207-16 1) on sh03-16n05.int: done (see logs/diag_A_52844111.out)
2026-11-19T12:51:12-0800 diag_A job 52844112 (fiducial results/scores/fiducial_superseded_51246207-16 2) on sh03-11n16.int: done (see logs/diag_A_52844112.out)
- **Set A regression diagnostic result (2026-11-20; 52844111 bank 1 sh03-16n05, 52844112 bank 2 sh03-11n16, commit bbcc037; `results/diag/diag_A_fiducial_bank{1,2}.json`):**
  - *Unexplained group* (14,731 / 14,705 rows, old top-node ESS ≥ 50): old and new stored scores both reproduce under either rule to max |diff| 1.4e-14, 0 rows > 1e-10. These are rounding-level differences (old and new runs on different A100 SKUs); `regress_A.py` used exact equality. Not real changes.
  - *Low-ESS mismatch group* (sampled 11,550 / 8,112): new rule → new scores max 1.1e-13 / 5.7e-14, 0 rows > 1e-10, so the new scores reproduce. Old rule → old scores does **not** fully reproduce: 291 / 53 rows > 1e-10, max 1.6e-3 / 1.9e-3. Cause not traced.
  - *Exact control* (10,085 / 10,429): new rule max 2.8e-14; old rule bank 1 has 5 rows > 1e-10 (max 3.3e-7).
  - **The pre-stated criterion (old→old and new→new both to rounding) was NOT met** on the old→old side. Reported to the author.
- **Author decision (2026-11-20, in session): accept the current (d8e886d) fiducial Set A scores as valid despite the failed old→old criterion.** This is a judgment made after seeing the diagnostic, departing from the check as stated. Reasoning: the new scores reproduce to rounding; the residual (≤ 1.9e-3, 10× below 0.02) concerns only the superseded scores. Superseded dir kept until a bank-1-vs-bank-2 comparison shows the residual is below the bound's latent-bank sampling scatter; delete only then. The fiducial GBDT cross-check is submitted now (it does not use the superseded scores).
- **Bank-scatter check, criterion stated before running (2026-11-20; `scripts/checks/bank_scatter_A.py`):** over fiducial Set A rows with m_cut ≥ bin edge and old top-node ESS < 50 or NaN, compute |bank1 − bank2| of the current scores. **Clean if the diag_A old→old max residual (1.9e-3) is below the median |bank1 − bank2|**, i.e. smaller than typical latent-bank sampling scatter. If clean, delete the superseded dir; otherwise report to the author and keep it.
- **Submitted (2026-11-20, commit 40b7b3a):** fiducial GBDT cross-check N_GC 1e6 job 53105435, 1e7 job 53105438 (kipac CPU, 16 cpus, 180G, 2 d); bank-scatter check 53105440 (kipac CPU). The gate-evaluation script is not written yet; it must apply P17 option 2 (exclude <21 rows from pooled quantities).
2026-11-20T10:28:15-0800 run_xcheck job 53105435 (fiducial 1000000) on sh04-14n13.int: done (see logs/run_xcheck_xcheck-fiducial-1e6_53105435.out)
2026-11-20T10:46:05-0800 run_xcheck job 53105438 (fiducial 10000000) on sh04-14n13.int: done (see logs/run_xcheck_xcheck-fiducial-1e7_53105438.out)
- **Bank-scatter check 53105440 (2026-11-20, sh02-03n65, commit 40baa2a): CLEAN.** Rows with m_cut ≥ bin edge (n 1,138,713): median |bank1 − bank2| 0.103 (p10 9.3e-3, p90 2.18). Low-ESS subset (908,249 / 908,654 rows): median 0.161. The diag_A old→old residual of 1.9e-3 is far below the median; 97.7% / 99.2% of rows exceed it. Per the pre-stated criterion and the author's 2026-11-20 decision, `results/scores/fiducial_superseded_51246207-16/` (148 MB) may be deleted. **Deletion pending:** the agent's rm was blocked by a permission prompt; the author deletes it.
- **Fiducial GBDT cross-check done (2026-11-20, sh04-14n13, commit 40baa2a):** 1e6 job 53105435 (train 6,000,000 / val 2,462,276 rows), 1e7 job 53105438 (train 15,000,000 / val 6,000,000 rows). The 1e7 train size is N_GC + 5e6 capped, weighted contaminants (`CONT_CAP_TRAIN`, CRITERIA §4.4), as designed. Best iteration / val logloss: 1e6 A 286/0.03532, B 365/0.03393, C 353/0.03394; 1e7 A 308/0.03544, B 351/0.03400, C 339/0.03400. 0 non-finite scores. Outputs are in `results/scores/fiducial/gbdt_{A,B,C}_N1e+0{6,7}.{npz,txt}`. Gate not yet evaluated.
- **Gate-evaluation script `scripts/eval_gate.py` (2026-11-20), interpretation choices logged before any run.** CRITERIA §7 / PLAN §3 do not specify these, so they are chosen conservatively: (1) the gate must hold against **both** latent banks: |P_bound(bank k) − P_GBDT(1e7)| ≤ 0.02 for k = 1, 2; (2) a (set, bin, c) cell is checked if the bound passes the §8 gates (raw TP ≥ 20,000, raw FP ≥ 100) in **either** bank, so more cells are checked; (3) the comparison uses point estimates (§7 names no CI); (4) curve flatness: |P_GBDT(1e7) − P_GBDT(1e6)| < 0.01 at the same cells; (5) the Set B bound uses the Set C scores (PLAN F7); (6) pooled cells exclude <21-bin rows (P17 option 2) and rank by the pooled score. A NaN difference counts as a failure. Output: `results/metrics/{cid}_gate.json`; exit 3 = FAILED → STOP and report.
2026-11-20T11:10:25-0800 eval_gate job 53111018 (fiducial) on sh03-03n72.int: exit 0 (see logs/eval_gate_53111018.out)
- **Fiducial validity gate PASSED (job 53111018, 2026-11-20, commit 6679c02; `results/metrics/fiducial_gate.json`):** 39 of 63 (set, bin, c) cells checked, 0 failed; the other 24 are GATED for the bound (<21 in all sets; >25 empty; 24–25 at c = 0.3/0.5). Largest |P_bound − P_GBDT(1e7)| is 0.0173 (Sets B/C, 23–24 bin, c = 0.3: bound 0.2660, GBDT 0.2487), below 0.02 but the closest cell. Largest |GBDT 1e7 − 1e6| ≈ 0.006 (A 23–24, c = 0.3). Pooled (excl. <21) at c = 0.5: bound A 0.853, C 0.856; GBDT(1e7) A 0.849, C 0.856.
- **Production bound, remaining 16 configs submitted (2026-11-20, commit 4d917cd, gccap/ unchanged since d8e886d, so the same bound code as fiducial):** 64 jobs (config × {C, A} × bank {1, 2}), owners, any A100, --requeue, after the fiducial gate passed (53111018). Job IDs (config set bank id):
  - arm_S C 1 53111911
  - arm_S C 2 53111912
  - arm_S A 1 53111913
  - arm_S A 2 53111914
  - corner_a C 1 53111916
  - corner_a C 2 53111917
  - corner_a A 1 53111918
  - corner_a A 2 53111919
  - corner_b C 1 53111921
  - corner_b C 2 53111922
  - corner_b A 1 53111923
  - corner_b A 2 53111925
  - corner_c C 1 53111926
  - corner_c C 2 53111927
  - corner_c A 1 53111928
  - corner_c A 2 53111929
  - depth_C10 C 1 53111930
  - depth_C10 C 2 53111931
  - depth_C10 A 1 53111932
  - depth_C10 A 2 53111933
  - depth_m0.5 C 1 53111934
  - depth_m0.5 C 2 53111935
  - depth_m0.5 A 1 53111936
  - depth_m0.5 A 2 53111938
  - depth_m1.0 C 1 53111939
  - depth_m1.0 C 2 53111941
  - depth_m1.0 A 1 53111942
  - depth_m1.0 A 2 53111943
  - depth_p0.5 C 1 53111944
  - depth_p0.5 C 2 53111945
  - depth_p0.5 A 1 53111946
  - depth_p0.5 A 2 53111947
  - depth_p1.0 C 1 53111948
  - depth_p1.0 C 2 53111949
  - depth_p1.0 A 1 53111951
  - depth_p1.0 A 2 53111952
  - feh_wide C 1 53111955
  - feh_wide C 2 53111956
  - feh_wide A 1 53111959
  - feh_wide A 2 53111960
  - lib_padova C 1 53111961
  - lib_padova C 2 53111962
  - lib_padova A 1 53111964
  - lib_padova A 2 53111965
  - paper_depth C 1 53111968
  - paper_depth C 2 53111973
  - paper_depth A 1 53111974
  - paper_depth A 2 53111976
  - pz_alt C 1 53111977
  - pz_alt C 2 53111979
  - pz_alt A 1 53111980
  - pz_alt A 2 53111981
  - ratio_100 C 1 53111982
  - ratio_100 C 2 53111983
  - ratio_100 A 1 53111984
  - ratio_100 A 2 53111985
  - ratio_10 C 1 53111986
  - ratio_10 C 2 53111987
  - ratio_10 A 1 53111988
  - ratio_10 A 2 53111989
  - slope_0.25 C 1 53111990
  - slope_0.25 C 2 53111991
  - slope_0.25 A 1 53111992
  - slope_0.25 A 2 53111993
  - Step 4 code is developed on branch `step4` in a separate worktree, so `main` (which these jobs run, and whose dirty-tree guard refuses on restart) stays clean.
- **Bound jobs batched (2026-11-20, author request, to spread group fairshare use over Thanksgiving):** 4 batches of 16 jobs (4 configs each). Batches 2–4 were given `scontrol update dependency=afterany:<all 16 jobs of the previous batch>`, so each batch starts once the previous one has finished (whatever the exit state). Batch 1 runs now.
  - batch 1: arm_S … corner_c (jobs 53111911–53111929)
  - batch 2: depth_C10 … depth_p0.5 (jobs 53111930–53111947)
  - batch 3: depth_p1.0 … paper_depth (jobs 53111948–53111976)
  - batch 4: pz_alt … slope_0.25 (jobs 53111977–53111993)
- **Step 4 implementation choices, M4–M6 and M8 (2026-11-20, branch `step4` commit bec9306, worktree `../gc-cap-step4`), logged before any run.** PLAN §4 fixes the search grid (30 draws) and 5-fold stratified CV inside the train set; these are the choices it leaves open:
  - **Train sets:** one per (config, regime), shared by all methods; seed key (config, train-N{N:.0e}, 0), i.e. the GBDT cross-check's replicate-0 set at 1e6. Regimes: paper 1,400, learning-curve 1e4 and 1e5, saturated 1e6. N_GC 1,400 maps to "train-N1e+03"; there is no 1e3 run, so the key is unique. Contaminants follow `build_train` (natural population, weighted only above the 5e6 cap, so the paper regime is unweighted at the true ratio, per PLAN §4).
  - **CV folds:** stratified on class × observed-i bin, seed key (config, cv, 10k + regime index) for Mk. **Search draws** are sampled uniformly with replacement from the grid, key (config, cv, 1000 + same). LightGBM seed = int_seed of the folds key.
  - **Selection:** lowest mean held-out importance-weighted binary logloss over the 5 folds; each fold fit early-stops (100 rounds, ≤ 5000) on its held-out fold. CRITERIA names GC-class F1 only for M0; logloss is used for the GBDT family because it is LightGBM's training objective and threshold-free.
  - **Final model:** refit on the full train set with the winning parameters for round(mean best fold iteration) rounds; no early stopping; the test set is never seen.
  - **M8 (PLAN F8):** weighted Fisher direction w = S_W⁻¹(μ_GC − μ_cont) on set A colors (importance-weighted means, pooled within-class covariance), refit in every fold and on the full train set; LightGBM on [projection, bin].
  - **Scoring:** the bound's rows `results/test_sub/{cid}.npz`, so method–bound gaps are paired. Output `results/scores/{cid}/M{k}_{regime}.npz`.
  - **Pilots:** role=pilot keys (config, pilot, 8000+/9000+), 3 draws, every 100th test row, `logs/methods_pilot/` only.
- **Step 4 implementation choices, M0–M3 and M7 (2026-11-20, branch `step4` commit 5c372d7), logged before any run.** Shared train sets, folds and seed scheme as for M4–M6/M8 above.
  - **M0, M2, M3 (RF):** CRITERIA §6 grid, 50 draws, 5-fold CV, selected by **GC-class F1, importance-weighted, at the predict() threshold** (weighted vote ≥ 0.5); the forest is fit with the same sample weights. "max_features: all" = sklearn None. Bin enters as one-hot columns (sklearn trees have no categoricals). The final model is refit on the full train set. Score = predict_proba[:, GC].
  - **M2:** importance-weighted PCA (4 components) of set A colors, refit in every fold.
  - **M3:** AE 5 → 7 (sigmoid) → 4 (linear latent) → 5 (linear decoder), importance-weighted MSE on weighted-standardized set A colors, Adam 1e-3, batch 256, ≤ 500 epochs, patience 20. Early stopping on a seeded random 10% of the rows it is fit on. Unsupervised; refit in every fold. The RF uses [latent, bin one-hot].
  - **M1:** inputs = weighted-standardized 15 colors + bin one-hot (**21 inputs**, since CRITERIA §3 requires bin membership; hidden layers 10, 5 ReLU as declared), weighted BCE, Adam 1e-3, batch 256, ≤ 500 epochs, patience 20. No search; 5-fold CV gives each fold's best epoch on its held-out fold; the final model is refit on the full train set for round(mean best epoch) epochs. Torch seed = folds key (+ fold index).
  - **M7 (XD):** own torch EM (float64, chunked) per class (GC vs all contaminants), importance-weighted responsibilities. Per-source covariance of the 5 set A colors from independent reported band errors (adjacent colors anti-correlated). K per class chosen by mean held-out weighted log-likelihood over the 5 folds (K_GC {2, 4, 8}, K_cont {8, 16, 32}). Init: weight-proportional random means, weighted class covariance, equal amplitudes; V += 1e-6 I; stop at Δ(mean ll) < 1e-6 or 500 iterations. Score = log-likelihood ratio + log P(bin|GC)/P(bin|cont) from weighted train fractions (constant within a bin, so it matters only for pooled ranking). The score is ±inf where a class has no train rows in a bin; no NaN.
  - **Bug found in unit tests (before any run):** M1/AE weights were initialized before seeding (not reproducible); fixed in 5c372d7.
- **Method pilots 53113500 (fiducial paper) and 53113503 (fiducial sat), M4–M6/M8, FAILED after 9 s (2026-11-20):** environment, not method code. `run_methods.sbatch` ran `git status` before loading the git module; the system git 1.8 cannot read worktrees ("Not a git repository: …/.git/worktrees/gc-cap-step4"). Fixed in step4 e10742a (modules loaded first). No method code ran. Not yet resubmitted.
- **Method pilots resubmitted (2026-11-20, step4 e10742a; logs only, `logs/methods_pilot/` in the worktree):** fiducial, role=pilot keys, 3 draws, ≤ 20 epochs, K grids {2}/{8}, every 100th test row. CPU (kipac) M0,M2,M4,M5,M6,M8: paper 53115406, sat 53115411. GPU (owners, any A100) M1,M3,M7: paper 53115407, sat 53115412. Purpose: cost and crash check only; pilot results never change the design.
2026-11-20T12:15:07-0800 run_bound job 53111921 (corner_b C 1) on sh03-16n06.int: done (see logs/run_bound_bound-corner_b-C-1_53111921.out)
- **Step 5 code (2026-11-20, step4 8e04f11 … fcef38d):** `gccap/analysis.py`, `scripts/analyse.py`, `gccap/verdicts.py`, `gccap/report.py`. Interpretation choices are in the module docstrings, logged here before any production run: the bound's point value and bootstrap use **bank 1**, with |bank 1 − bank 2| reported as MC error; a gap/difference cell needs **both** estimators to pass the §8 gates; method → bound set M0–M4, M8 → A, M5, M7 → B, M6 → C; pooled excludes <21 for all estimators (P17); V1 depth groups exclude arm_S and paper_depth; sanity (ii) uses the step-wise difference of the two configs' independent bootstraps; verdicts are withheld if any gate or sanity test fails or is NOT RUN. Bugs found in development: empty-bin bootstrap crash; sanity (i) permuted labels rather than scores (labels lost their weights); both fixed.
- **Development analysis of fiducial (2026-11-20, 20 resamples, `logs/analyse_dev/` in the worktree, not a result): sanity (iii) C ≥ A looks likely to FAIL in the 21–22 bin.** Bound C − bound A = −0.0027 / −0.0027 / −0.0014 at c = 0.3 / 0.5 / 0.7, with CIs entirely below 0; the same sign in bank 2 (A 0.9845 / 0.9784 / 0.9656 vs C 0.9830 / 0.9764 / 0.9646). In the same cells the GBDT on set C (1e7) exceeds the Set C bound (0.9851 vs 0.9815 at c = 0.3). All other evaluable cells pass. Not yet official (needs the full 1000-resample run). Reported to the author; nothing changed.
- **Method pilots, attempt 2 (2026-11-20):** CPU 53115406/53115411 refused (dirty tree: uncommitted Step 5 files in the worktree); GPU 53115407/53115412 cancelled before start. Attempt 3: CPU 53116515/53116519 FAILED (grid files missing in the worktree: wrong relative symlink). Links fixed; CPU resubmitted as **53118251 (paper), 53118259 (sat)**; GPU **53116518 (paper), 53116521 (sat)** still pending and will see the fixed links. Environment only; no method code ran.
2026-11-20T12:26:29-0800 run_methods job 53118251 (fiducial paper 0,2,4,5,6,8 --pilot) on sh04-11n16.int: done (see logs/run_methods_methods-pilot-fiducial-paper-cpu_53118251.out)
- **Set C large-bank diagnostic submitted (2026-11-20, author approved; job 53124507, owners any A100, step4 commit 46f4847, `scripts/checks/diag_C.py`):** re-scores every fiducial row in bins 21–22 (test) and 22–23 (control) with a 10× latent bank (1e7 GC, 4e7 galaxy; seed key (fiducial, pilot, 9901); no top-up) and compares precision at c = 0.3/0.5/0.7 with the production Set A and Set C bank-1 scores on the same rows (200-resample paired bootstrap). **Criterion, stated before running:** Monte Carlo noise explains sanity (iii) if C(10×) − A is ≥ 0 (point estimate, and CI not entirely below 0) in all three 21–22 cells, and C(10×) moves little relative to C(bank 1) in 22–23. Otherwise the cause is unexplained and goes back to the author. Diagnostic only; no scores are replaced. Output `results/diag/diag_C_fiducial.json`.
- **Author decision (2026-11-20): P18 option 1** for sanity (iv) (see AMENDMENTS_PROPOSED P18): precision per bin vs a 1-NN noise-free reference, pass if within 0.02 in every non-gated cell; implemented after all bound jobs finish.
2026-11-20T13:44:01-0800 run_bound job 53111912 (arm_S C 2) on sh03-15n16.int: done (see logs/run_bound_bound-arm_S-C-2_53111912.out)
2026-11-20T13:44:28-0800 run_bound job 53111911 (arm_S C 1) on sh03-16n03.int: done (see logs/run_bound_bound-arm_S-C-1_53111911.out)
2026-11-20T21:31:14-0800 run_methods job 53118259 (fiducial sat 0,2,4,5,6,8 --pilot) on sh03-03n16.int: done (see logs/run_methods_methods-pilot-fiducial-sat-cpu_53118259.out)
2026-11-21T19:42:21-0800 run_bound job 53111916 (corner_a C 1) on sh03-18n01.int: done (see logs/run_bound_bound-corner_a-C-1_53111916.out)
2026-11-22T05:59:03-0800 run_bound job 53111917 (corner_a C 2) on sh03-16n01.int: done (see logs/run_bound_bound-corner_a-C-2_53111917.out)
2026-11-22T21:08:28-0800 run_bound job 53111919 (corner_a A 2) on sh03-16n03.int: done (see logs/run_bound_bound-corner_a-A-2_53111919.out)
2026-11-23T04:22:54-0800 run_bound job 53111922 (corner_b C 2) on sh03-16n06.int: done (see logs/run_bound_bound-corner_b-C-2_53111922.out)
2026-11-23T10:15:33-0800 run_methods job 53116518 (fiducial paper 1,3,7 --pilot) on sh03-14n13.int: done (see logs/run_methods_methods-pilot-fiducial-paper-gpu_53116518.out)
2026-11-23T11:45:21-0800 run_bound job 53111918 (corner_a A 1) on sh03-16n07.int: done (see logs/run_bound_bound-corner_a-A-1_53111918.out)
2026-11-24T05:00:57-0800 run_bound job 53111926 (corner_c C 1) on sh03-16n01.int: done (see logs/run_bound_bound-corner_c-C-1_53111926.out)
2026-11-24T10:42:49-0800 run_bound job 53111928 (corner_c A 1) on sh03-16n05.int: done (see logs/run_bound_bound-corner_c-A-1_53111928.out)
2026-11-24T14:45:21-0800 run_bound job 53111923 (corner_b A 1) on sh03-16n06.int: done (see logs/run_bound_bound-corner_b-A-1_53111923.out)
- **arm_S A 1 (53111913) TIMEOUT (2026-11-24T04:23, 2-day limit) at 200/679 chunks.** Chunks done are kept (resume on restart). Chunk time grew from ~240 s (corner_a A) to ~1,400 s as top-up grew the latent banks to ~1.4M; arm_S A 2 (53111914, running) is at 195/679, ~1,100 s/chunk. Estimated ~150–190 GPU-h left per bank. Not resubmitted yet.
- **Batch 2 released from arm_S (2026-11-24, author decision):** batch-2 jobs 53111930–53111947 dependency changed to `afterany:53111925:53111927:53111929` (the other remaining batch-1 jobs), dropping 53111914/53111913, so arm_S A no longer blocks batches 2–4. Scheduling only; no design change.
- **arm_S A 1 resubmitted (2026-11-24, author request) as job 53597447** (owners, any A100, commit 55f25f4); resumes from chunk 200 of 679.
2026-11-25T02:41:40-0800 run_bound job 53111927 (corner_c C 2) on sh03-18n07.int: done (see logs/run_bound_bound-corner_c-C-2_53111927.out)
- **arm_S A 2 resubmit queued (2026-11-25, author request) as job 53650985** (owners, any A100, commit 23bcc77), `afternotok:53111914`: starts only if 53111914 times out or fails (expected timeout ~chunk 290 of 679 on 2026-11-26); resumes from saved chunks.
- **Batch 2 released early (2026-11-25, author decision, Thanksgiving; fairshare spacing no longer needed):** dependencies cleared on all 16 batch-2 jobs (depth_C10, depth_m0.5, depth_m1.0, depth_p0.5; 53111930–53111947), which had waited on 53111925/53111929. Batches 3–4 still chained on batch 2. Scheduling only; no design change.
2026-11-25T21:15:28-0800 run_bound job 53111925 (corner_b A 2) on sh03-18n09.int: done (see logs/run_bound_bound-corner_b-A-2_53111925.out)
2026-11-26T17:47:01-0800 run_bound job 53111930 (depth_C10 C 1) on sh03-16n01.int: done (see logs/run_bound_bound-depth_C10-C-1_53111930.out)
2026-11-27T02:54:35-0800 run_bound job 53111934 (depth_m0.5 C 1) on sh03-13n16.int: done (see logs/run_bound_bound-depth_m0.5-C-1_53111934.out)
2026-11-27T05:15:56-0800 run_bound job 53111931 (depth_C10 C 2) on sh03-18n07.int: done (see logs/run_bound_bound-depth_C10-C-2_53111931.out)
2026-11-27T05:55:34-0800 run_bound job 53111929 (corner_c A 2) on sh03-18n03.int: done (see logs/run_bound_bound-corner_c-A-2_53111929.out)
2026-11-27T09:15:55-0800 run_bound job 53111935 (depth_m0.5 C 2) on sh03-14n05.int: done (see logs/run_bound_bound-depth_m0.5-C-2_53111935.out)
2026-11-27T20:21:07-0800 run_bound job 53111939 (depth_m1.0 C 1) on sh03-18n07.int: done (see logs/run_bound_bound-depth_m1.0-C-1_53111939.out)
2026-11-28T02:06:46-0800 run_bound job 53111941 (depth_m1.0 C 2) on sh03-14n09.int: done (see logs/run_bound_bound-depth_m1.0-C-2_53111941.out)
2026-11-28T02:20:31-0800 run_bound job 53111938 (depth_m0.5 A 2) on sh03-17n16.int: done (see logs/run_bound_bound-depth_m0.5-A-2_53111938.out)
2026-11-28T11:10:52-0800 run_bound job 53111944 (depth_p0.5 C 1) on sh03-14n05.int: done (see logs/run_bound_bound-depth_p0.5-C-1_53111944.out)
2026-11-28T11:13:45-0800 run_bound job 53111936 (depth_m0.5 A 1) on sh03-14n03.int: done (see logs/run_bound_bound-depth_m0.5-A-1_53111936.out)
2026-11-28T12:18:32-0800 diag_C job 53124507 on sh03-14n15.int: done (see logs/diag_C_53124507.out in the step4 worktree)
2026-11-28T20:30:22-0800 run_bound job 53111945 (depth_p0.5 C 2) on sh03-14n07.int: done (see logs/run_bound_bound-depth_p0.5-C-2_53111945.out)
2026-11-28T21:11:45-0800 run_bound job 53111943 (depth_m1.0 A 2) on sh03-18n09.int: done (see logs/run_bound_bound-depth_m1.0-A-2_53111943.out)
2026-11-28T21:27:07-0800 run_bound job 53111946 (depth_p0.5 A 1) on sh03-18n03.int: done (see logs/run_bound_bound-depth_p0.5-A-1_53111946.out)
2026-11-28T23:06:53-0800 run_bound job 53111942 (depth_m1.0 A 1) on sh03-16n03.int: done (see logs/run_bound_bound-depth_m1.0-A-1_53111942.out)
2026-11-29T02:04:55-0800 run_bound job 53111947 (depth_p0.5 A 2) on sh03-18n03.int: done (see logs/run_bound_bound-depth_p0.5-A-2_53111947.out)
2026-11-30T21:42:28-0800 run_bound job 53111932 (depth_C10 A 1) on sh03-16n06.int: done (see logs/run_bound_bound-depth_C10-A-1_53111932.out)
2026-11-30T21:52:05-0800 run_bound job 53111933 (depth_C10 A 2) on sh03-11n16.int: done (see logs/run_bound_bound-depth_C10-A-2_53111933.out)
2026-12-01T02:23:22-0800 run_bound job 53111948 (depth_p1.0 C 1) on sh03-11n12.int: done (see logs/run_bound_bound-depth_p1.0-C-1_53111948.out)
2026-12-01T02:28:19-0800 run_bound job 53111949 (depth_p1.0 C 2) on sh03-16n05.int: done (see logs/run_bound_bound-depth_p1.0-C-2_53111949.out)
- **Batch 4 released early (2026-12-01, author decision):** dependencies cleared on all 16 batch-4 jobs (pz_alt, ratio_10, ratio_100, slope_0.25; 53111977–53111993), which had waited (`afterany`) on the 14 batch-3 jobs. All 30 batch-3/4 jobs now pending on resources only. Scheduling only; no design change.
2026-12-01T06:25:25-0800 run_bound job 53111956 (feh_wide C 2) on sh03-18n07.int: done (see logs/run_bound_bound-feh_wide-C-2_53111956.out)
2026-12-01T09:59:48-0800 run_bound job 53111961 (lib_padova C 1) on sh03-14n05.int: done (see logs/run_bound_bound-lib_padova-C-1_53111961.out)
- **arm_S A resume chain (2026-12-01):** A-2 timed out twice (53111914, 53650985; 417/679 chunks on disk); A-1 timed out once (53111913) and resubmit 53597447 was preempted/requeued (357/679 chunks). No gccap/scripts changes between 8f2dfb9 and 1a7300a, so chunks are consistent. Queued chunk-resume jobs with `--dependency=singleton`: A-2 54340137, 54340140; A-1 54340143, 54340146 (after 53597447). Scheduling only; no design change.
2026-12-02T01:44:55-0800 run_bound job 53111952 (depth_p1.0 A 2) on sh03-16n05.int: done (see logs/run_bound_bound-depth_p1.0-A-2_53111952.out)
2026-12-02T01:50:10-0800 run_bound job 53111951 (depth_p1.0 A 1) on sh03-16n02.int: done (see logs/run_bound_bound-depth_p1.0-A-1_53111951.out)
2026-12-02T08:25:53-0800 run_bound job 53111955 (feh_wide C 1) on sh03-16n03.int: done (see logs/run_bound_bound-feh_wide-C-1_53111955.out)
2026-12-02T10:25:24-0800 run_bound job 53111960 (feh_wide A 2) on sh03-18n07.int: done (see logs/run_bound_bound-feh_wide-A-2_53111960.out)
2026-12-02T12:08:59-0800 run_bound job 53111959 (feh_wide A 1) on sh03-18n09.int: done (see logs/run_bound_bound-feh_wide-A-1_53111959.out)
2026-12-02T12:22:53-0800 run_bound job 53111962 (lib_padova C 2) on sh03-14n15.int: done (see logs/run_bound_bound-lib_padova-C-2_53111962.out)
2026-12-03T00:17:11-0800 run_bound job 53111965 (lib_padova A 2) on sh03-16n01.int: done (see logs/run_bound_bound-lib_padova-A-2_53111965.out)
2026-12-03T02:53:51-0800 run_bound job 53111968 (paper_depth C 1) on sh03-16n03.int: done (see logs/run_bound_bound-paper_depth-C-1_53111968.out)
2026-12-03T03:24:10-0800 run_bound job 53111973 (paper_depth C 2) on sh03-16n03.int: done (see logs/run_bound_bound-paper_depth-C-2_53111973.out)
2026-12-03T15:16:04-0800 run_bound job 53111977 (pz_alt C 1) on sh03-17n13.int: done (see logs/run_bound_bound-pz_alt-C-1_53111977.out)
2026-12-03T16:04:18-0800 run_bound job 53111964 (lib_padova A 1) on sh03-16n03.int: done (see logs/run_bound_bound-lib_padova-A-1_53111964.out)
2026-12-03T23:34:58-0800 run_bound job 53111979 (pz_alt C 2) on sh03-14n07.int: done (see logs/run_bound_bound-pz_alt-C-2_53111979.out)
2026-12-05T23:53:24-0800 run_bound job 53111980 (pz_alt A 1) on sh03-18n15.int: done (see logs/run_bound_bound-pz_alt-A-1_53111980.out)
2026-12-06T10:40:54-0800 run_bound job 53111976 (paper_depth A 2) on sh03-15n16.int: done (see logs/run_bound_bound-paper_depth-A-2_53111976.out)
2026-12-06T18:08:25-0800 run_bound job 53111982 (ratio_100 C 1) on sh03-16n02.int: done (see logs/run_bound_bound-ratio_100-C-1_53111982.out)
2026-12-06T18:41:05-0800 run_bound job 53111983 (ratio_100 C 2) on sh03-16n02.int: done (see logs/run_bound_bound-ratio_100-C-2_53111983.out)
- **Resource requests trimmed (2026-12-07, author approval):** observed bound-job MaxRSS ≤ 10.6 GB (incl. arm_S A 53111913/14, 53650985), so `--mem` lowered 96G → 24G in `scripts/slurm/run_bound.sbatch` and on all 14 pending bound jobs (`scontrol update`; billing 43 → 25). Time limits on pending jobs lowered to fit observed runtimes (Set C max 2h04m; pz_alt A-1 8h10m): ratio_10 C 1/2 and slope_0.25 C 1/2 (53111986/87/90/91) → 6h; pz_alt A 2 (53111981) → 24h. Set A jobs for ratio_10, slope_0.25 and arm_S keep 2 days (no runtime data / long). GPU constraint unchanged. Scheduling only; no change to gccap/ code or computation, so arm_S chunk consistency is unaffected.
2026-12-07T04:28:53-0800 run_bound job 53111974 (paper_depth A 1) on sh03-16n03.int: done (see logs/run_bound_bound-paper_depth-A-1_53111974.out)
2026-12-07T05:01:16-0800 run_bound job 53111986 (ratio_10 C 1) on sh03-16n03.int: done (see logs/run_bound_bound-ratio_10-C-1_53111986.out)
2026-12-07T06:28:03-0800 run_bound job 53111987 (ratio_10 C 2) on sh03-16n01.int: done (see logs/run_bound_bound-ratio_10-C-2_53111987.out)
2026-12-07T08:39:35-0800 run_bound job 53111981 (pz_alt A 2) on sh03-16n03.int: done (see logs/run_bound_bound-pz_alt-A-2_53111981.out)
2026-12-07T10:26:48-0800 run_bound job 53111985 (ratio_100 A 2) on sh03-18n03.int: done (see logs/run_bound_bound-ratio_100-A-2_53111985.out)
2026-12-07T21:31:38-0800 run_bound job 53111990 (slope_0.25 C 1) on sh03-14n13.int: done (see logs/run_bound_bound-slope_0.25-C-1_53111990.out)
2026-12-08T10:34:02-0800 run_bound job 53111984 (ratio_100 A 1) on sh03-16n06.int: done (see logs/run_bound_bound-ratio_100-A-1_53111984.out)
2026-12-09T05:23:49-0800 run_bound job 53111989 (ratio_10 A 2) on sh03-14n09.int: done (see logs/run_bound_bound-ratio_10-A-2_53111989.out)
2026-12-09T14:53:45-0800 run_bound job 53111991 (slope_0.25 C 2) on sh03-13n16.int: done (see logs/run_bound_bound-slope_0.25-C-2_53111991.out)
2026-12-09T23:57:04-0800 run_bound job 53111988 (ratio_10 A 1) on sh03-13n16.int: done (see logs/run_bound_bound-ratio_10-A-1_53111988.out)
