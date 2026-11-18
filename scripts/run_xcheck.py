"""GBDT cross-check models for one (configuration, N_GC) (PLAN §3 "Cross-check (gate)", §4 GBDT-xcheck).

Builds train + validation sets from the production keys (config_id, train-N{N}, 0/1) (xcheck.train_key),
fits one fixed-hyperparameter LightGBM per feature set A/B/C, and scores the bound's test set
results/test_sub/{cid}.npz, so the gate compares the bound and the GBDT on the same rows.
Output: results/scores/{cid}/gbdt_{set}_N{N}.npz (score + header) and the booster as .txt. Existing
outputs are skipped, so a preempted job resumes per feature set (the train set is rebuilt from seed).
The gate itself is evaluated separately from these scores and the bound scores.
--smoke: N_GC 1e4, role=pilot keys, every 100th test row, writes to logs/xcheck_smoke/ only.
Usage: run_xcheck.py CONFIG_ID N_GC THREADS [--smoke]
"""
import json
import os
import subprocess
import sys
import time

import numpy as np

from gccap import frozen as F
from gccap import population, seeds, xcheck
from gccap.grids import load_grid

F.check_criteria()
cid, n_gc, threads = sys.argv[1], int(float(sys.argv[2])), int(sys.argv[3])
smoke = "--smoke" in sys.argv[4:]
cfg = F.CONFIGS[cid]
m5 = np.array(F.m5(cfg))
src = f"results/test_sub/{cid}.npz"
d = np.load(src)
te = {k: d[k] for k in ("f_obs", "bin", "cls", "weight")}
if smoke:
    n_gc = 10_000
    te = {k: v[::100] for k, v in te.items()}
    keys = [[cid, "pilot", 71], [cid, "pilot", 72]]
    outdir = "logs/xcheck_smoke"
else:
    keys = [list(xcheck.train_key(cid, n_gc, rep)) for rep in (0, 1)]
    outdir = f"results/scores/{cid}"
os.makedirs(outdir, exist_ok=True)
tag = f"N{n_gc:.0e}"
todo = [s for s in xcheck.SETS if not os.path.exists(f"{outdir}/gbdt_{s}_{tag}.npz")]
print(f"{cid} {tag} smoke={smoke}: test rows {te['cls'].size}, sets to do {todo}", flush=True)
if not todo:
    sys.exit(0)

t0 = time.time()
stars = population.load_star_bank() if cfg["stars"] else None
sim = population.Simulator(cfg, load_grid(cfg["library"], "gc"), load_grid(cfg["library"], "galaxy"), stars)
tr, va, info = xcheck.build_sets(sim, cid, cfg, n_gc, rngs=tuple(seeds.rng(*k) for k in keys))
t_build = round(time.time() - t0, 1)
print(f"train {tr['cls'].size} val {va['cls'].size} rows, built in {t_build} s", flush=True)

hdr = {"config_id": cid, "n_gc": n_gc, "smoke": smoke, "seed_keys": {"train": keys[0], "val": keys[1]},
       "fit_seed_key": keys[0], "params": xcheck.PARAMS, "n_estimators_max": xcheck.N_ESTIMATORS_MAX,
       "early_stopping": xcheck.EARLY_STOPPING, "test_file": src,
       "test_seed_key": json.loads(str(d["header"]))["seed_key"], "n_test": int(te["cls"].size),
       "sizes": {"train": int(tr["cls"].size), "val": int(va["cls"].size)},
       "set_info": json.loads(json.dumps(info, default=float)), "build_s": t_build, "threads": threads,
       "criteria_sha256": F.sha256_file("CRITERIA.md"), "amendments_sha256": F.sha256_file("AMENDMENTS.md"),
       "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
       "slurm_job": os.environ.get("SLURM_JOB_ID"), "node": os.uname().nodename}

for fset in todo:
    t1 = time.time()
    booster, fit_info = xcheck.fit(tr, va, fset, m5, seeds.int_seed(*keys[0]), threads)
    t_fit = round(time.time() - t1, 1)
    s = xcheck.score(booster, te, fset, m5)
    h = dict(hdr, set=fset, fit=fit_info, fit_s=t_fit)
    out = f"{outdir}/gbdt_{fset}_{tag}"
    booster.save_model(out + ".txt", num_iteration=booster.best_iteration)
    tmp = out + f".tmp{os.getpid()}.npz"
    np.savez(tmp, header=json.dumps(h), score=s)
    os.replace(tmp, out + ".npz")
    print(f"set {fset}: fit {t_fit} s, {json.dumps(fit_info)}, nonfinite scores {int((~np.isfinite(s)).sum())}",
          flush=True)
