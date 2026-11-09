"""Break down non-finite bound scores by class, magnitude bin and sign. Usage: nonfinite_rows.py CID"""
import glob, sys
import numpy as np
cid = sys.argv[1]
d = np.load(f"results/test_sub/{cid}.npz")
print("test keys:", d.files)
cls, b = d["cls"] if "cls" in d.files else d["label"], d["bin"]
for s in sorted(glob.glob(f"results/scores/{cid}/*")):
    sc = np.concatenate([np.load(f)["score"] for f in sorted(glob.glob(f"{s}/*.npz"))])
    bad = ~np.isfinite(sc)
    print(s, "nonfinite", bad.sum(), "+inf", np.isposinf(sc).sum(), "-inf", np.isneginf(sc).sum(), "nan", np.isnan(sc).sum())
    for c in np.unique(cls[bad]):
        for bb in np.unique(b[bad & (cls == c)]):
            m = (cls == c) & (b == bb)
            print(f"  cls={c} bin={bb}: {int((bad & m).sum())} of {int(m.sum())}")
