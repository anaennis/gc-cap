"""Print test rows whose bound score is NaN. Usage: nan_rows.py CID SETDIR"""
import glob, sys
import numpy as np
cid, s = sys.argv[1], sys.argv[2]
d = np.load(f"results/test_sub/{cid}.npz")
sc = np.concatenate([np.load(f)["score"] for f in sorted(glob.glob(f"results/scores/{cid}/{s}/*.npz"))])
np.set_printoptions(precision=4, linewidth=200)
for i in np.flatnonzero(np.isnan(sc)):
    print(i, d["cls"][i], d["bin"][i], d["mag_true"][i], d["f_obs"][i])
