"""Old vs new Set C scores: rows that were not topped up in the old run (both ESS >= 50) must match exactly.
Usage: regress_C.py CID OLD_DIR"""
import glob, sys
import numpy as np
cid, old = sys.argv[1], sys.argv[2]
def load(d):
    fs = sorted(glob.glob(f"{d}/*.npz"))
    return {k: np.concatenate([np.load(f)[k] for f in fs]) for k in ("score", "ess_gc", "ess_cont")}
for bank in ("C_bank1", "C_bank2"):
    o, n = load(f"{old}/{bank}"), load(f"results/scores/{cid}/{bank}")
    assert o["score"].shape == n["score"].shape, (o["score"].shape, n["score"].shape)
    keep = (o["ess_gc"] >= 50) & (o["ess_cont"] >= 50)
    a, b = o["score"][keep], n["score"][keep]
    same = (a == b) | (np.isnan(a) & np.isnan(b))
    d = np.abs(a - b)[np.isfinite(a) & np.isfinite(b)]
    print(f"{bank}: rows {o['score'].size}, not topped up (old) {keep.sum()}, exact match {same.sum()}, "
          f"mismatch {(~same).sum()}, max |diff| {d.max() if d.size else 0:.3e}")
    t = ~keep
    print(f"  topped-up rows {t.sum()}: old nonfinite {(~np.isfinite(o['score'][t])).sum()}, "
          f"new nonfinite {(~np.isfinite(n['score'][t])).sum()}, new +inf {np.isposinf(n['score']).sum()} (all rows)")
