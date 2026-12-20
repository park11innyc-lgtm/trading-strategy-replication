"""Batch-1 runner. Refuses to run unless the registration files are committed and unchanged.
Usage: python -m rep.run_batch1   (from the repo root, after data.fetch_and_split())"""
import json, os, subprocess, sys
import numpy as np, pandas as pd
from . import battery as B
from .strategies import S, build, factors_m
from .data import ROOT, DEV_END

REG = ["PREREG_STUDY1_v1.md", "rep/strategies.py", "rep/battery.py", "rep/published.csv", "rep/run_batch1.py"]
MIN_OOS = 60
BLK = {"m": (3, 6, 12), "d": (5, 21, 63)}


def registration_guard():
    for f in REG:
        log = subprocess.run(["git", "-C", ROOT, "log", "--format=%H", "--", f], capture_output=True, text=True)
        if not log.stdout.strip():
            sys.exit(f"REFUSED: {f} is not committed (pre-registration must exist before any result)")
    dirty = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", "HEAD", "--"] + REG)
    if dirty.returncode != 0:
        sys.exit("REFUSED: registration files differ from the committed version")
    return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def md_table(df):
    h = "| id | " + " | ".join(df.columns) + " |"
    sep = "|" + "---|" * (len(df.columns) + 1)
    body = ["| " + str(i) + " | " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |"
            for i, r in zip(df.index, df.values)]
    return "\n".join([h, sep] + body)


def to_monthly(x):
    return (1 + x).groupby(x.index.to_period("M")).prod().sub(1).to_timestamp("M")


def win(df, a, b):
    return df[(df.index >= pd.Timestamp(a)) & (df.index <= pd.Timestamp(b) + pd.offsets.MonthEnd(0))]


def main():
    head = registration_guard()
    pub = pd.read_csv(os.path.join(ROOT, "rep", "published.csv")).set_index("id")
    fm = factors_m()
    rows, monthly_net = [], {}
    trials = os.path.join(ROOT, "results", "TRIALS.jsonl")
    for s in S:
        if s.get("skip"):
            print(f"SKIP {s['id']}: {s['skip']}")
            continue
        out, legs = build(s, "base")
        stress, _ = build(s, "stress")
        freq = "d" if s["kind"] == "td" else "m"
        ann = np.sqrt(252 if freq == "d" else 12)
        is_ = win(out, s["is_start"], s["is_end"])
        oos_start = (pd.Timestamp(s["is_end"]) + pd.offsets.MonthEnd(0) + pd.Timedelta(days=1))
        oos = out[(out.index >= oos_start) & (out.index <= DEV_END)]
        oos_s = stress[(stress.index >= oos_start) & (stress.index <= DEV_END)]
        pub_cut = pd.Timestamp(f"{s['pub']}-12-31")
        post_sample, post_pub = oos[oos.index <= pub_cut], oos[oos.index > pub_cut]
        # reproduction on IS gross (monthly-equivalent t for daily rules)
        g_is = is_["gross"]
        t_rep = B.tstat_mean(g_is)
        mean_rep_pct = float((to_monthly(g_is) if freq == "d" else g_is).mean() * 100)
        p = pub.loc[s["id"]] if s["id"] in pub.index else None
        rep = B.reproduction(t_rep, mean_rep_pct,
                             t_pub=None if p is None or pd.isna(p.t_pub) else float(p.t_pub),
                             mean_pub=None if p is None or pd.isna(p.mean_pub_pct_month) else float(p.mean_pub_pct_month))
        n_m = len(to_monthly(oos["net"])) if freq == "d" else len(oos)
        row = dict(id=s["id"], cite=s["cite"], legs="/".join(legs), reproduction=rep, t_rep_is=round(t_rep, 2),
                   is_sr=round(B.sr(is_["net"]) * ann, 2), oos_months=n_m,
                   oos_sr_net=round(B.sr(oos["net"]) * ann, 2), oos_sr_stress=round(B.sr(oos_s["net"]) * ann, 2),
                   decay_oos=round(oos["gross"].mean() / g_is.mean(), 2) if g_is.mean() else np.nan,
                   decay_postpub=round(post_pub["gross"].mean() / g_is.mean(), 2) if len(post_pub) and g_is.mean() else np.nan)
        x = oos["net"].values
        t1 = [B.mean_test(x, b, seed=7) for b in BLK[freq]]
        row["p_mid"] = t1[1][0]
        row["T1"] = all(lb > 0 for _, lb in t1)
        if s["kind"] in ("ls", "bab"):
            base = fm.loc[oos.index, ["Mkt-RF", "Mom", "ST_Rev"]]
            own = {"MOM": "Mom", "STREV": "ST_Rev"}.get(s["id"])
            if own:
                base = base.drop(columns=own)
            t2 = [B.alpha_test(x, base.values, b, seed=11) for b in BLK[freq]]
            row["alpha_m_pct"] = round(t2[0][0] * 100, 3)
            row["shift_p"] = np.nan
        else:
            t2 = [B.sharpe_diff_test(x, oos["mkt"].values, b, seed=11) for b in BLK[freq]]
            row["alpha_m_pct"] = np.nan
            row["shift_p"] = round(B.circular_shift_p(oos["pos"].values, oos["mkt"].values,
                                                      63 if freq == "d" else 12, 5 if freq == "d" else 1)[0], 4)
        row["T2"] = all(lb > 0 for _, lb in t2)
        monthly_net[s["id"]] = to_monthly(oos["net"]) if freq == "d" else oos["net"]
        with open(trials, "a") as f:
            f.write(json.dumps({"id": s["id"], "phase": "study1_oos", "cost": "base", "commit": head}) + "\n")
        rows.append(row)

    R = pd.DataFrame(rows).set_index("id")
    n_trials = len({json.loads(l)["id"] for l in open(trials)})
    srs = pd.Series({k: B.sr(v) for k, v in monthly_net.items()})
    var_sr = float(srs.var(ddof=1))
    R["dsr"] = [round(B.dsr(monthly_net[i].values, n_trials, var_sr), 3) for i in R.index]
    R["holm"] = B.holm(R["p_mid"].values)
    R["p_mid"] = R["p_mid"].round(4)

    def verdict(r):
        if r.reproduction == "NOT_REPRODUCED":
            return "NOT_REPRODUCED"
        if r.oos_months < MIN_OOS:
            return "UNDERPOWERED"
        timing_ok = pd.isna(r.shift_p) or r.shift_p < 0.05
        if r.T1 and r.T2 and r.holm and r.dsr >= 0.95 and timing_ok:
            return "PASS" + (" (exploratory)" if r.reproduction == "UNVERIFIABLE" else "")
        if r.T1 and r.holm and not r.T2:
            return "ATTRIBUTED"
        return "FAIL"
    R["verdict"] = R.apply(verdict, axis=1)
    R["study2_pool"] = R.apply(lambda r: r.reproduction != "NOT_REPRODUCED" and not r.verdict.startswith("PASS"), axis=1)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    R.to_csv(os.path.join(ROOT, "results", "batch1.csv"))
    pd.DataFrame(monthly_net).to_csv(os.path.join(ROOT, "results", "batch1_oos_monthly_net.csv"))
    cols = ["reproduction", "t_rep_is", "is_sr", "oos_months", "oos_sr_net", "oos_sr_stress", "decay_oos",
            "decay_postpub", "alpha_m_pct", "shift_p", "p_mid", "holm", "dsr", "T1", "T2", "verdict"]
    md = [f"# Batch 1 results (registration commit {head[:10]}, N trials = {n_trials})", "",
          md_table(R[cols])]
    open(os.path.join(ROOT, "results", "BATCH1_RESULTS.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
