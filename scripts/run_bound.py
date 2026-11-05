"""Production bound scores for one (configuration, feature set, latent bank) (CRITERIA §7, PLAN §3).

Test set: results/test_sub/{cid}.npz (GCs subsampled to quota, author decision 2026-11-05).
Banks: L_GC = 1e6, L_cont = 4e6 from seed key (cid, latent-bank-k, 0), plus 3× fresh latents from
(cid, latent-bank-k, 1) forming the 4× top-up bank used for objects with ESS < 50 (bound.TopUp).
Set B is not scored: Bound(B) = Bound(C) by construction (PLAN F7).
Rows are scored in fixed chunks written to results/scores/{cid}/{set}_bank{k}/chunk_NNNNN.npz; existing
chunks are skipped, so a preempted or timed-out job resumes where it stopped.
Usage: run_bound.py CONFIG_ID {C|A} {1|2}
"""
import json
import os
import subprocess
import sys
import time

import numpy as np
import torch

from gccap import bound, population, seeds
from gccap import frozen as F
from gccap.grids import load_grid

CHUNK = {"C": 100_000, "A": 10_000}

F.check_criteria()
cid, fset, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
assert fset in CHUNK and k in (1, 2)
cfg = F.CONFIGS[cid]
m5 = np.array(F.m5(cfg))
src = f"results/test_sub/{cid}.npz"
d = np.load(src)
f_obs, bins = d["f_obs"].astype(np.float64), d["bin"]
n = f_obs.shape[0]
outdir = f"results/scores/{cid}/{fset}_bank{k}"
os.makedirs(outdir, exist_ok=True)
starts = list(range(0, n, CHUNK[fset]))
todo = [i for i, s in enumerate(starts) if not os.path.exists(f"{outdir}/chunk_{i:05d}.npz")]
print(f"{cid} set {fset} bank {k}: {n} rows, {len(starts)} chunks, {len(todo)} to do", flush=True)
if not todo:
    sys.exit(0)

role = f"latent-bank-{k}"
keys = {"base": [cid, role, 0], "topup": [cid, role, 1]}
t0 = time.time()
stars = population.load_star_bank() if cfg["stars"] else None
sim = population.Simulator(cfg, load_grid(cfg["library"], "gc"), load_grid(cfg["library"], "galaxy"), stars)
gc0, ct0 = bound.make_banks(sim, cfg, seeds.int_seed(*keys["base"]))
gc1, ct1 = bound.make_banks(sim, cfg, seeds.int_seed(*keys["topup"]), n_gc=3_000_000, n_gal=12_000_000)
lik = {"gc": bound.TopUp(bound.Likelihood(gc0, m5), bound.Likelihood(bound.topup_bank(gc0, gc1), m5)),
       "cont": bound.TopUp(bound.Likelihood(ct0, m5), bound.Likelihood(bound.topup_bank(ct0, ct1), m5))}
t_banks = round(time.time() - t0, 1)
print(f"banks {t_banks} s", flush=True)

hdr = {"config_id": cid, "set": fset, "bank": k, "seed_keys": keys, "test_file": src,
       "test_seed_key": json.loads(str(d["header"]))["seed_key"],
       "bank_sizes": {"gc": int(gc0.F.shape[0]), "cont": int(ct0.F.shape[0]),
                      "gc_topup": int(gc0.F.shape[0] + gc1.F.shape[0]),
                      "cont_topup": int(ct0.F.shape[0] + ct1.F.shape[0])},
       "min_ess": bound.TopUp.MIN_ESS, "criteria_sha256": F.sha256_file("CRITERIA.md"),
       "amendments_sha256": F.sha256_file("AMENDMENTS.md"),
       "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
       "slurm_job": os.environ.get("SLURM_JOB_ID"), "node": os.uname().nodename,
       "device": str(bound.device()), "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
       "banks_s": t_banks}

for i in todo:
    s, e = starts[i], min(n, starts[i] + CHUNK[fset])
    t1 = time.time()
    for v in lik.values():
        v.n_eval = v.n_topped = 0
    if fset == "C":
        score, info = bound.score_C(f_obs[s:e], lik["gc"], lik["cont"])
    else:
        score, info = bound.score_A(f_obs[s:e], bins[s:e], lik["gc"], lik["cont"], m5)
    h = dict(hdr, rows=[s, e], chunk_s=round(time.time() - t1, 1),
             topup={name: [v.n_topped, v.n_eval] for name, v in lik.items()})
    out = f"{outdir}/chunk_{i:05d}.npz"
    tmp = out[:-4] + f".tmp{os.getpid()}.npz"
    np.savez(tmp, header=json.dumps(h), score=score, **info)
    os.replace(tmp, out)
    print(f"chunk {i} rows {s}-{e} {h['chunk_s']} s topup {h['topup']}", flush=True)
