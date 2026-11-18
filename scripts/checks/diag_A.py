"""Diagnose the Set A old-vs-new regression mismatches (RUN_LOG 2026-11-18, check_A 52836126).
Hypothesis: the only change affecting rows with m_cut >= bin upper edge is the d8e886d TopUp fix (NaN ESS now
tops up), acting at nodes that need not dominate the integral. Test: re-score sampled rows at the current
commit with both TopUp rules. If the hypothesis holds, the old rule reproduces the old scores and the new rule
the new scores, to rounding. Rows: every mismatched m_cut >= edge row whose old top-node ESS was >= 50 (the
unexplained group), every 10th other mismatched row, every 100th exact-match row (control). Deterministic
stride sampling, no RNG. Usage: diag_A.py CID OLD_DIR BANK(1|2)"""
import glob, json, sys
import numpy as np
from gccap import bound, population, seeds
from gccap import frozen as F
from gccap.grids import load_grid

F.check_criteria()
cid, old, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
cfg = F.CONFIGS[cid]
m5 = np.array(F.m5(cfg))
d = np.load(f"results/test_sub/{cid}.npz")
f_obs, bins = d["f_obs"].astype(np.float64), d["bin"]
mags = 31.4 - 2.5 * np.log10(f_obs)
keep = bound.cut_mag_i(mags - mags[:, [F.I_BAND]], m5) >= np.array(F.BIN_EDGES + (bound.A_RANGE_HI,))[bins]


def load(p):
    fs = sorted(glob.glob(f"{p}/chunk_*.npz"))
    return {x: np.concatenate([np.load(f)[x] for f in fs]) for x in ("score", "ess_gc_top_node", "ess_cont_top_node")}


o, n = load(f"{old}/A_bank{k}"), load(f"results/scores/{cid}/A_bank{k}")
mis = keep & (o["score"] != n["score"])
hi_ess = (o["ess_gc_top_node"] >= 50) & (o["ess_cont_top_node"] >= 50)
groups = {"unexplained": np.nonzero(mis & hi_ess)[0],
          "lowess_mismatch": np.nonzero(mis & ~hi_ess)[0][::10],
          "exact_control": np.nonzero(keep & ~mis)[0][::100]}
rows = np.concatenate(list(groups.values()))
print({g: int(v.size) for g, v in groups.items()}, flush=True)


class TopUpOld(bound.TopUp):
    """Pre-d8e886d rule: ess < MIN_ESS (False for NaN, so zero-likelihood nodes are not topped up)."""
    def logp(self, f):
        out, ess = self.base.logp(f)
        low = ess < self.MIN_ESS
        self.n_eval += int(ess.size)
        self.n_topped += int(low.sum())
        if low.any():
            out[low], ess[low] = self.big.logp(np.asarray(f)[low])
        return out, ess


role = f"latent-bank-{k}"
stars = population.load_star_bank() if cfg["stars"] else None
sim = population.Simulator(cfg, load_grid(cfg["library"], "gc"), load_grid(cfg["library"], "galaxy"), stars)
gc0, ct0 = bound.make_banks(sim, cfg, seeds.int_seed(cid, role, 0))
gc1, ct1 = bound.make_banks(sim, cfg, seeds.int_seed(cid, role, 1), n_gc=3_000_000, n_gal=12_000_000)
base = {"gc": bound.Likelihood(gc0, m5), "cont": bound.Likelihood(ct0, m5)}
big = {"gc": bound.Likelihood(bound.topup_bank(gc0, gc1), m5), "cont": bound.Likelihood(bound.topup_bank(ct0, ct1), m5)}

res = {}
for rule, cls in (("old_rule", TopUpOld), ("new_rule", bound.TopUp)):
    s = np.empty(rows.size)
    for c in range(0, rows.size, 10_000):  # same chunk size as production Set A
        r = rows[c:c + 10_000]
        s[c:c + 10_000], _ = bound.score_A(f_obs[r], bins[r], cls(base["gc"], big["gc"]), cls(base["cont"], big["cont"]), m5)
        print(f"{rule} {c + r.size}/{rows.size}", flush=True)
    res[rule] = s

out = {"config": cid, "bank": k, "groups": {}}
i = 0
for g, v in groups.items():
    sl = slice(i, i + v.size); i += v.size
    st = {"n": int(v.size)}
    for rule, ref in (("old_rule", "old"), ("new_rule", "new")):
        for tgt, arr in (("old", o["score"]), ("new", n["score"])):
            dd = np.abs(res[rule][sl] - arr[v])
            st[f"{rule}_vs_{tgt}"] = {"max_abs": float(dd.max()) if dd.size else 0.0,
                                     "n_gt_1e-10": int((dd > 1e-10).sum()), "n_exact": int((dd == 0).sum())}
    out["groups"][g] = st
print(json.dumps(out, indent=1))
json.dump(out, open(f"results/diag/diag_A_{cid}_bank{k}.json", "w"), indent=1)
