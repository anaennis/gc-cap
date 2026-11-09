"""Count Set A rows whose A2-cut limit m_cut falls inside their bin (rows the quadrature fix changes)."""
import sys
import numpy as np
from gccap import bound
from gccap import frozen as F
cid = sys.argv[1]
d = np.load(f"results/test_sub/{cid}.npz")
m5 = np.array(F.m5(F.CONFIGS[cid]))
mags = 31.4 - 2.5 * np.log10(d["f_obs"].astype(np.float64))
mc = bound.cut_mag_i(mags - mags[:, [F.I_BAND]], m5)
hi = np.array(F.BIN_EDGES + (bound.A_RANGE_HI,))[d["bin"]]
c = mc < hi
print(f"{cid}: {c.sum()} of {c.size} rows have m_cut inside their bin")
for b in range(F.N_BINS):
    m = d["bin"] == b
    print(f"  bin {F.BIN_LABELS[b]}: {(c & m).sum()} of {m.sum()}")
