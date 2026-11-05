"""Subsample test-set GCs to the §4.4 quota per bin (author decision 2026-11-05).

In each bin with more than test_gc_per_bin(config) GCs, keep a uniform random subset of exactly that many
(without replacement, seed key (config_id, "test", 1)). Kept GCs carry weight n_b / kept_b so the class
ratio within each bin, and so precision, is unchanged in expectation. Bins at or below quota and all
contaminant rows are untouched. Input results/test/{cid}.npz is kept. Output results/test_sub/{cid}.npz.
Restartable: an existing output is left alone.
Usage: subsample_test.py CONFIG_ID
"""
import json
import os
import subprocess
import sys

import numpy as np

from gccap import frozen as F
from gccap import seeds
from gccap.sample import CLASS_GC

F.check_criteria()
cid = sys.argv[1]
src, outdir = f"results/test/{cid}.npz", "results/test_sub"
out = f"{outdir}/{cid}.npz"
if os.path.exists(out):
    print(f"{out} exists; skipping", flush=True)
    sys.exit(0)
os.makedirs(outdir, exist_ok=True)

d = np.load(src)
hdr_in = json.loads(str(d["header"]))
t = {k: d[k] for k in d.files if k != "header"}
quota = F.test_gc_per_bin(cid)
key = [cid, "test", 1]
rng = seeds.rng(*key)
gc = t["cls"] == CLASS_GC
keep = ~gc
weight = t["weight"].astype(np.float64).copy()
n_before, n_after = [], []
for b in range(F.N_BINS):
    idx = np.nonzero(gc & (t["bin"] == b))[0]
    n_before.append(int(idx.size))
    if idx.size > quota:
        sel = np.sort(rng.choice(idx, quota, replace=False))
        weight[sel] *= idx.size / quota
    else:
        sel = idx
    keep[sel] = True
    n_after.append(int(sel.size))
t["weight"] = weight
t = {k: v[keep] for k, v in t.items()}

hdr = dict(hdr_in, subsample={"seed_key": key, "quota": quota, "gc_per_bin_before": n_before,
                              "gc_per_bin_after": n_after, "source": src, "source_sha256": F.sha256_file(src)},
           n_rows=int(t["cls"].size), slurm_job=os.environ.get("SLURM_JOB_ID"), node=os.uname().nodename,
           commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip())
print(json.dumps(hdr), flush=True)
tmp = out[:-4] + f".tmp{os.getpid()}.npz"
np.savez(tmp, header=json.dumps(hdr), **t)
os.replace(tmp, out)
json.dump(hdr, open(out[:-4] + ".json", "w"), indent=1)
