"""Bank-1 vs bank-2 scatter of current Set A scores, as the sampling-noise scale for the diag_A
old->old residual. Rows: m_cut >= bin upper edge, both finite. Usage: bank_scatter_A.py CID OLD_DIR"""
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
n1, n2 = load(f"results/scores/{cid}/A_bank1"), load(f"results/scores/{cid}/A_bank2")
o1, o2 = load(f"{old}/A_bank1"), load(f"{old}/A_bank2")
keep = (mc >= hi) & np.isfinite(n1["score"]) & np.isfinite(n2["score"])
for name, o in (("bank1", o1), ("bank2", o2)):
    low = ~((o["ess_gc_top_node"] >= 50) & (o["ess_cont_top_node"] >= 50))
    for grp, m in (("all", keep), ("old_lowess", keep & low)):
        dd = np.abs(n1["score"] - n2["score"])[m]
        q = np.quantile(dd, [0.1, 0.5, 0.9, 0.99])
        print(f"{name} low-ESS def, {grp}: n {m.sum()}, |b1-b2| p10 {q[0]:.3e} p50 {q[1]:.3e} p90 {q[2]:.3e} p99 {q[3]:.3e}, "
              f"frac > 1.9e-3 {(dd > 1.9e-3).mean():.3f}")
