"""Count NaN/inf per array in score chunks. Usage: check_scores.py CID"""
import glob, sys
import numpy as np
cid = sys.argv[1]
for d in sorted(glob.glob(f"results/scores/{cid}/*")):
    r = {}
    for f in sorted(glob.glob(f"{d}/*.npz")):
        z = np.load(f)
        for k in z.files:
            a = z[k]
            if a.dtype.kind != "f":
                continue
            x = r.setdefault(k, [0, 0, 0])
            x[0] += int(np.isnan(a).sum()); x[1] += int(np.isinf(a).sum()); x[2] += a.size
    print(d)
    for k, (n, i, t) in r.items():
        print(f"  {k:24s} nan={n:9d} inf={i:9d} of {t}")
