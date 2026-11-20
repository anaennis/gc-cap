"""Bound validity gate (CRITERIA §7, PLAN §3 "Cross-check (gate)") for one configuration.

Compares the bound (both latent banks) with the GBDT cross-check on the rows of results/test_sub/{cid}.npz,
per (set, bin, c) and pooled. Interpretation choices, logged in RUN_LOG before the first run:
  - the gate must hold against BOTH latent banks (each is an estimate of the primary estimator);
  - a cell is checked if the bound passes the §8 gates (raw TP ≥ 20,000, raw FP ≥ 100) in EITHER bank;
  - agreement is on point estimates; Set B bound = Set C bound scores (PLAN F7);
  - pooled cells exclude <21-bin rows (P17 option 2); the <21 per-bin cells are reported as usual (GATED).
Checks: |P_bound(bank k) − P_GBDT(1e7)| ≤ 0.02 for k = 1, 2, and |P_GBDT(1e7) − P_GBDT(1e6)| < 0.01.
Output: results/metrics/{cid}_gate.json. Exit code 3 if the gate fails (STOP; report the failing cells).
Usage: eval_gate.py CID
"""
import glob, json, os, subprocess, sys
import numpy as np

from gccap import frozen as F
from gccap import metrics, sample

TOL_BOUND = 0.02  # CRITERIA §7
TOL_CURVE = 0.01  # CRITERIA §7, strict <
N_GCS = (1_000_000, 10_000_000)


def load_bound(cid, s, bank):
    fs = sorted(glob.glob(f"results/scores/{cid}/{s}_bank{bank}/*.npz"))
    if not fs:
        raise SystemExit(f"missing bound scores {cid} {s} bank {bank}")
    return np.concatenate([np.load(f)["score"] for f in fs]), [json.loads(str(np.load(f)["header"])) for f in fs[:1]]


def main(cid):
    d = np.load(f"results/test_sub/{cid}.npz")
    is_gc, b, w = d["cls"] == sample.CLASS_GC, d["bin"], d["weight"].astype(np.float64)
    n = is_gc.size
    scores, headers = {}, {}
    for s in ("A", "C"):
        for k in (1, 2):
            scores[("bound", s, k)], headers[f"bound_{s}_bank{k}"] = load_bound(cid, s, k)
    for s in ("A", "B", "C"):
        for N in N_GCS:
            z = np.load(f"results/scores/{cid}/gbdt_{s}_N{N:.0e}.npz")
            scores[("gbdt", s, N)] = z["score"]
            headers[f"gbdt_{s}_N{N:.0e}"] = [json.loads(str(z["header"]))]
    for key, v in scores.items():
        if v.size != n:
            raise SystemExit(f"{key}: {v.size} scores for {n} test rows")
        if np.isnan(v).any():
            raise SystemExit(f"{key}: NaN scores")

    cells, fails = [], []
    groups = [(F.BIN_LABELS[i], b == i) for i in range(F.N_BINS)] + [("pooled_excl<21", b != 0)]
    for s in ("A", "B", "C"):
        bs = "C" if s == "B" else s
        for label, m in groups:
            for c in F.COMPLETENESS:
                r = {"set": s, "bin": label, "c": c, "n_rows": int(m.sum()), "n_gc": int((is_gc & m).sum())}
                for k in (1, 2):
                    p, tp, fp = metrics.precision_at(scores[("bound", bs, k)][m], is_gc[m], w[m], c)
                    r[f"bound{k}"] = {"P": p, "tp_raw": tp, "fp_raw": fp, "gate": metrics.gate(tp, fp)}
                for N in N_GCS:
                    p, tp, fp = metrics.precision_at(scores[("gbdt", s, N)][m], is_gc[m], w[m], c)
                    r[f"gbdt_N{N:.0e}"] = {"P": p, "tp_raw": tp, "fp_raw": fp, "gate": metrics.gate(tp, fp)}
                r["checked"] = bool(r["bound1"]["gate"] or r["bound2"]["gate"])
                if r["checked"]:
                    g7, g6 = r["gbdt_N1e+07"]["P"], r["gbdt_N1e+06"]["P"]
                    r["d_bound1"] = r["bound1"]["P"] - g7
                    r["d_bound2"] = r["bound2"]["P"] - g7
                    r["d_curve"] = g7 - g6
                    r["fail"] = [x for x, ok in (
                        ("bound1_vs_gbdt1e7", abs(r["d_bound1"]) <= TOL_BOUND),
                        ("bound2_vs_gbdt1e7", abs(r["d_bound2"]) <= TOL_BOUND),
                        ("gbdt_curve", abs(r["d_curve"]) < TOL_CURVE)) if not ok]  # NaN fails
                    if r["fail"]:
                        fails.append(r)
                cells.append(r)
                st = ("GATED" if not r["checked"] else "FAIL " + ",".join(r["fail"]) if r["fail"] else "ok")
                print(f"{s} {label:>15} c={c}: bound {r['bound1']['P']:.4f}/{r['bound2']['P']:.4f} "
                      f"(TP {r['bound1']['tp_raw']}, FP {r['bound1']['fp_raw']}) gbdt 1e6 "
                      f"{r['gbdt_N1e+06']['P']:.4f} 1e7 {r['gbdt_N1e+07']['P']:.4f}  {st}")

    n_chk = sum(r["checked"] for r in cells)
    out = {"config": cid, "passed": n_chk > 0 and not fails, "n_cells": len(cells), "n_checked": n_chk,
           "n_failed": len(fails), "tol_bound": TOL_BOUND, "tol_curve": TOL_CURVE,
           "job": os.environ.get("SLURM_JOB_ID"),
           "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
           "inputs": headers, "cells": cells}
    os.makedirs("results/metrics", exist_ok=True)
    with open(f"results/metrics/{cid}_gate.json", "w") as f:
        json.dump(out, f, indent=1, default=float)
    print(f"{cid}: gate {'PASSED' if out['passed'] else 'FAILED'}; {n_chk} of {len(cells)} cells checked, "
          f"{len(fails)} failed")
    if not out["passed"]:
        sys.exit(3)


if __name__ == "__main__":
    main(sys.argv[1])
