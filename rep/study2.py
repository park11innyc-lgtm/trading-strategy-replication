"""Study 2: do study-1 losers combine into a winner? Frozen by PREREG_STUDY2_v1.md.
Phase A (fit window, dev data only): weights for 9 primary combinations; exhaustive subset search
(2^16-1 subsets x 3 methods) to measure what snooping would find. Phase B (sealed holdout, one read):
every primary combination, the search winner, and the study-1 confirmation rows."""
import itertools, json, os, subprocess, sys
import numpy as np, pandas as pd
from . import battery as B, strategies as ST, data as D

ROOT = D.ROOT
FIT = ("1964-01-31", "2012-12-31")
POOL = ["SIZE", "VALUE", "MOM", "STREV", "LTREV", "PROF", "ASSETG", "ACCR", "NSI", "IVOL", "EP",
        "SMA10", "HALLOWEEN", "TSMOM", "TOM", "MONDAY"]
XS = POOL[:11]
TIMING = POOL[11:]
SUBSETS = {"ALL": POOL, "XS": XS, "TIMING": TIMING}
METHODS = ("EW", "IV", "STACK")
REBAL_COST = 0.0005          # per month, combination-level rebalancing haircut
BLK = (3, 6, 12)


def monthly(s, loader):
    ST.load_dev = loader                      # strategies module reads through this name
    out, _ = ST.build(ST.BY_ID[s], "base")
    x = out["net"]
    if ST.BY_ID[s]["kind"] == "td":
        x = (1 + x).groupby(x.index.to_period("M")).prod().sub(1).to_timestamp("M")
    x.index = x.index + pd.offsets.MonthEnd(0)
    return x


def weights(F, method):
    """F: fit-window returns (T x k). EW: equal; IV: 1/vol (model-wringer combine.weights rule);
    STACK: diagonal mean-variance, w_i proportional to max(0, mean_i / var_i) (all zero -> EW)."""
    k = F.shape[1]
    if method == "EW":
        w = np.ones(k)
    elif method == "IV":
        w = 1 / F.std(ddof=1)
    else:
        w = np.maximum(0, F.mean() / F.var(ddof=1))
        if w.sum() == 0:
            w = np.ones(k)
    w = np.asarray(w, float)
    return w / w.sum()


def spa(X, block=6, n=2000, seed=0):
    """Hansen (2005) consistent SPA test, benchmark = cash (zero excess return). X: T x m returns.
    H0: no strategy has a positive mean. Returns p-value."""
    X = np.asarray(X, float)
    T, m = X.shape
    mu = X.mean(0)
    rng = np.random.default_rng(seed)
    boots = np.empty((n, m))
    for i in range(n):
        ix = B._block_idx(T, block, rng)
        boots[i] = X[ix].mean(0)
    om = np.sqrt(T) * boots.std(0, ddof=1)
    om[om == 0] = np.inf
    t_obs = max(0.0, np.max(np.sqrt(T) * mu / om))
    g = mu * (mu <= -om / np.sqrt(T) * np.sqrt(2 * np.log(np.log(T))))   # keep only clearly negative means
    t_b = np.maximum(0, np.max(np.sqrt(T) * (boots - mu + g) / om, axis=1))
    return float((1 + np.sum(t_b >= t_obs)) / (n + 1))


def subset_search(F):
    """All 2^k-1 subsets x 3 methods on the fit window. Returns (n_trials, best key, its fit Sharpe,
    var of fit Sharpes) - selection uses the fit window only."""
    A = F.values
    k = A.shape[1]
    masks = np.array(list(itertools.product([0, 1], repeat=k))[1:], float)    # (2^k-1) x k
    vol = A.std(0, ddof=1)
    mv = np.maximum(0, A.mean(0) / A.var(0, ddof=1))
    best, best_sr, srs = None, -np.inf, []
    for meth, base in (("EW", np.ones(k)), ("IV", 1 / vol), ("STACK", mv)):
        W = masks * base
        zero = W.sum(1) == 0
        W[zero] = masks[zero]                                                   # STACK all-zero -> EW
        W = W / W.sum(1, keepdims=True)
        R = A @ W.T - REBAL_COST                                                # T x subsets
        s = R.mean(0) / R.std(0, ddof=1)
        srs.append(s)
        j = int(np.argmax(s))
        if s[j] > best_sr:
            best_sr, best = s[j], (meth, tuple(np.array(F.columns)[masks[j] == 1]))
    srs = np.concatenate(srs)
    return len(srs), best, float(best_sr), float(np.var(srs, ddof=1))


def evaluate(x, fm, tag):
    p6 = None
    t1, t2 = [], []
    for b in BLK:
        p, lb = B.mean_test(x.values, b, seed=21)
        t1.append(lb)
        if b == 6:
            p6 = p
        t2.append(B.alpha_test(x.values, fm.loc[x.index, ["Mkt-RF", "Mom", "ST_Rev"]].values, b, seed=23)[1])
    return dict(combo=tag, hold_months=len(x), hold_sr=round(B.sr(x) * np.sqrt(12), 2),
                hold_mean_pct=round(x.mean() * 100, 3), p_mid=round(p6, 4),
                H1=all(l > 0 for l in t1), H2=all(l > 0 for l in t2))


def main():
    unlock = open(os.path.join(ROOT, "HOLDOUT_UNLOCK")).read().strip()
    reg = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", unlock, "--", "PREREG_STUDY2_v1.md", "rep/study2.py",
                          "rep/strategies.py", "rep/battery.py", "rep/data.py"])
    if reg.returncode != 0:
        sys.exit("REFUSED: study-2 registration files differ from the unlock commit")
    dev = D.load_dev

    def both(name):
        return pd.concat([D.load_dev(name), D.load_holdout(name)])
    # ---- Phase A: fit window, dev only
    Fdev = pd.DataFrame({s: monthly(s, dev) for s in POOL}).loc[FIT[0]:FIT[1]]
    assert Fdev.notna().all().all(), Fdev.isna().sum()
    W = {(sub, m): weights(Fdev[SUBSETS[sub]], m) for sub in SUBSETS for m in METHODS}
    n_search, best, best_fit_sr, var_search = subset_search(Fdev)
    # ---- Phase B: the one holdout read
    Fall = pd.DataFrame({s: monthly(s, both) for s in POOL})
    H = Fall.loc["2013-01-31":"2022-12-31"]
    assert len(H) == 120 and H.notna().all().all()
    ST.load_dev = both
    fm = ST.factors_m()
    ST.load_dev = dev
    rows, combo_ret = [], {}
    for (sub, m), w in W.items():
        x = (H[SUBSETS[sub]] * w).sum(1) - REBAL_COST
        combo_ret[f"{sub}-{m}"] = x
        r = evaluate(x, fm, f"{sub}-{m}")
        r["weights"] = json.dumps(dict(zip(SUBSETS[sub], np.round(w, 3))))
        rows.append(r)
    R = pd.DataFrame(rows).set_index("combo")
    R["holm"] = B.holm(R["p_mid"].values)
    n_primary_trials = 9 + 16                                     # study-1 strategies + primary combos
    C = pd.DataFrame(combo_ret)
    var_p = float(C.apply(B.sr).var(ddof=1))
    R["dsr"] = [round(B.dsr(C[c].values, n_primary_trials, var_p), 3) for c in R.index]
    spa_p = spa(C.values)
    R["verdict"] = ["WINNER" if (r.H1 and r.H2 and r.holm and r.dsr >= 0.95 and spa_p < 0.05) else "NO"
                    for r in R.itertuples()]
    # search arm
    meth, members = best
    wb = weights(Fdev[list(members)], meth)
    xb = (H[list(members)] * wb).sum(1) - REBAL_COST
    xb_fit = (Fdev[list(members)] * wb).sum(1) - REBAL_COST
    srch = evaluate(xb, fm, f"SEARCH-{meth}")
    srch.update(members=",".join(members), fit_sr=round(best_fit_sr * np.sqrt(12), 2), n_search=n_search,
                fit_dsr=round(B.dsr(xb_fit.values, n_search, var_search), 3))
    # diversification arithmetic for ALL-IV (model-wringer combine.predicted_sharpe)
    s_bar = float(Fdev.apply(B.sr).mean()) * np.sqrt(12)
    c = Fdev.corr().values
    rho = float((c.sum() - len(c)) / (len(c) * (len(c) - 1)))
    pred = s_bar * np.sqrt(16 / (1 + 15 * rho))
    conf = pd.DataFrame({"hold_sr": H.apply(B.sr) * np.sqrt(12)}).round(2)
    # ---- write
    out = os.path.join(ROOT, "results")
    R.to_csv(os.path.join(out, "study2_primary.csv"))
    C.to_csv(os.path.join(out, "study2_holdout_monthly.csv"))
    conf.to_csv(os.path.join(out, "study1_holdout_confirmation.csv"))
    head = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    with open(os.path.join(ROOT, "results", "TRIALS.jsonl"), "a") as f:
        f.write(json.dumps({"id": "study2", "primary": 9, "search": n_search, "commit": head}) + "\n")
    cols = ["hold_months", "hold_sr", "hold_mean_pct", "p_mid", "holm", "dsr", "H1", "H2", "verdict"]
    from .run_batch1 import md_table
    md = [f"# Study 2 results — holdout 2013-01..2022-12, one read (unlock {unlock[:10]})", "",
          f"SPA p (9 primary combos vs cash) = {spa_p:.4f}", "", md_table(R[cols]), "",
          "## Search arm (the snooping measurement)",
          f"Best of {n_search:,} subset x method combinations on the fit window: {srch['combo']} of {srch['members']}",
          f"fit Sharpe {srch['fit_sr']}, fit-window DSR with N={n_search:,}: {srch['fit_dsr']}; "
          f"holdout Sharpe {srch['hold_sr']}, mean {srch['hold_mean_pct']}%/mo, p {srch['p_mid']}, H1 {srch['H1']}, H2 {srch['H2']}",
          "", "## Diversification arithmetic (fit window)",
          f"mean component Sharpe {s_bar:.2f}, mean pairwise corr {rho:.3f}, predicted 16-way Sharpe {pred:.2f}; "
          f"ALL-EW fit Sharpe {B.sr((Fdev*W[('ALL','EW')]).sum(1)-REBAL_COST)*np.sqrt(12):.2f}",
          "", "## Study-1 holdout confirmation (annualized net Sharpe, 2013-2022)", "", md_table(conf.T)]
    open(os.path.join(out, "STUDY2_RESULTS.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    print("\nweights:\n" + R["weights"].to_string())


if __name__ == "__main__":
    main()
