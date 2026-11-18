"""Old vs new Set A scores: rows whose A2-cut limit m_cut is at or beyond their bin's upper edge
(quadrature unchanged by d8e886d) must match exactly. Usage: regress_A.py CID OLD_DIR"""
import glob, sys
import numpy as np
from gccap import bound
from gccap import frozen as F
cid, old = sys.argv[1], sys.argv[2]
d = np.load(f"results/test_sub/{cid}.npz")
m5 = np.array(F.m5(F.CONFIGS[cid]))
mags = 31.4 - 2.5 * np.log10(d["f_obs"].astype(np.float64))
mc = bound.cut_mag_i(mags - mags[:, [F.I_BAND]], m5)
hi = np.array(F.BIN_EDGES + (bound.A_RANGE_HI,))[d["bin"]]
def load(p):
    fs = sorted(glob.glob(f"{p}/*.npz"))
    return {k: np.concatenate([np.load(f)[k] for f in fs]) for k in ("score", "ess_gc_top_node", "ess_cont_top_node")}
for bank in ("A_bank1", "A_bank2"):
    o, n = load(f"{old}/{bank}"), load(f"results/scores/{cid}/{bank}")
    assert o["score"].shape == n["score"].shape == mc.shape, (o["score"].shape, n["score"].shape, mc.shape)
    keep = mc >= hi
    a, b = o["score"][keep], n["score"][keep]
    same = (a == b) | (np.isnan(a) & np.isnan(b))
    fin = np.isfinite(a) & np.isfinite(b)
    dd = np.abs(a - b)[fin]
    print(f"{bank}: rows {mc.size}, m_cut >= bin edge {keep.sum()}, exact match {same.sum()}, "
          f"mismatch {(~same).sum()} (both finite {(~same & fin).sum()}), max |diff| {dd.max() if dd.size else 0:.3e}")
    lowess = ~((o["ess_gc_top_node"][keep] >= 50) & (o["ess_cont_top_node"][keep] >= 50))
    print(f"  of mismatches, old top-node ESS < 50 or NaN: {(~same & lowess).sum()}")
    print(f"  new nonfinite (all rows): nan {np.isnan(n['score']).sum()}, +inf {np.isposinf(n['score']).sum()}, -inf {np.isneginf(n['score']).sum()}")
