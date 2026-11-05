"""Production test set for one configuration (CRITERIA §4.4, AMENDMENTS A2/A3, PLAN §5).

GCs: test_gc_per_bin(config) per bin, or GC_DRAW_CAP draws. Contaminants: TEST_CONT_PER_BIN per bin
(sizing pilot 51098851), or CONT_DRAW_CAP draws per class. Seed key (config_id, "test", 0).
Restartable: an existing output is left alone. --smoke uses tiny caps, role=pilot and writes to logs/.
Usage: build_test.py CONFIG_ID [--smoke]
"""
import json
import os
import subprocess
import sys
import time

import numpy as np

from gccap import frozen as F
from gccap import population, sample, seeds
from gccap.grids import load_grid

F.check_criteria()
cid, smoke = sys.argv[1], "--smoke" in sys.argv[2:]
cfg = F.CONFIGS[cid]
if smoke:
    role, gc_cap, cont_cap, outdir = "pilot", 2_000_000, 2_000_000, "logs/test_smoke"
else:
    role, gc_cap, cont_cap, outdir = "test", F.GC_DRAW_CAP, F.CONT_DRAW_CAP, "results/test"
key = [cid, role, 0]
out = f"{outdir}/{cid}.npz"
if os.path.exists(out):
    print(f"{out} exists; skipping", flush=True)
    sys.exit(0)
os.makedirs(outdir, exist_ok=True)

t0 = time.time()
stars = population.load_star_bank() if cfg["stars"] else None
sim = population.Simulator(cfg, load_grid(cfg["library"], "gc"), load_grid(cfg["library"], "galaxy"), stars)
t, info = sample.build_test(seeds.rng(*key), sim, cfg, F.test_gc_per_bin(cid), F.TEST_CONT_PER_BIN,
                            gc_draw_cap=gc_cap, cont_draw_cap=cont_cap)
hdr = {"config_id": cid, "config": cfg, "seed_key": key, "gc_per_bin_target": F.test_gc_per_bin(cid),
       "cont_per_bin_target": list(F.TEST_CONT_PER_BIN), "gc_draw_cap": gc_cap, "cont_draw_cap": cont_cap,
       "info": json.loads(json.dumps(info, default=float)), "n_rows": int(t["cls"].size),
       "slurm_job": os.environ.get("SLURM_JOB_ID"), "node": os.uname().nodename,
       "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
       "elapsed_s": round(time.time() - t0, 1)}
print(json.dumps(hdr), flush=True)
tmp = out[:-4] + f".tmp{os.getpid()}.npz"
np.savez(tmp, header=json.dumps(hdr), **t)
os.replace(tmp, out)
json.dump(hdr, open(out[:-4] + ".json", "w"), indent=1)
