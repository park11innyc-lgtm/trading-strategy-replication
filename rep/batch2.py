"""Batch 2 (PREREG_BATCH2_v1.md): IMOM, FXMOM, OVN on Dukascopy bid/ask bars from dukascopy-node v1.52.0.
Input files (gitignored), one per instrument x side, as written by the CLI:
  data/b2/raw/<instrument>-<tf>-<side>-<from>-<to>.csv   columns: timestamp,open,high,low,close
timestamp = epoch ms UTC or an ISO/'YYYY-MM-DD HH:mm' string in UTC.
USA500 uses m30 bars (all rule times sit on the 30-minute grid); FX uses d1 bars."""
import glob, hashlib, json, os, subprocess, sys
import numpy as np, pandas as pd
from . import battery as B

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "b2", "raw")
END = pd.Timestamp("2022-12-31 23:59", tz="UTC")
NY = "America/New_York"
IDX = "usa500idxusd"
FX = {"eurusd": 1, "gbpusd": 1, "audusd": 1, "nzdusd": 1,       # +1: quote is USD per unit of currency
      "usdjpy": -1, "usdchf": -1, "usdcad": -1, "usdnok": -1, "usdsek": -1}
WIN = {"IMOM": ("2011-01-01", "2013-12-31", "2014-01-01"),
       "FXMOM": ("2003-01-01", "2010-12-31", "2011-01-01"),
       "OVN": (None, None, "2011-01-01")}
MIN_OOS_M = 60


def read_side(inst, side):
    fs = sorted(glob.glob(os.path.join(RAW, f"{inst}-*-{side}-*.csv")))
    if not fs:
        raise FileNotFoundError(f"{inst} {side}")
    d = pd.concat([pd.read_csv(f) for f in fs]).drop_duplicates("timestamp")
    t = d["timestamp"]
    ts = pd.to_datetime(t, unit="ms", utc=True) if np.issubdtype(t.dtype, np.number) else pd.to_datetime(t, utc=True)
    d.index = ts
    d = d.sort_index()
    d = d[d.index <= END]
    return d[["open", "close"]]


def quotes(inst):
    b, a = read_side(inst, "bid"), read_side(inst, "ask")
    q = b.join(a, lsuffix="_b", rsuffix="_a", how="inner")
    return q


def ny_frame(q):
    """Index converted to New York wall time (DST handled by zoneinfo)."""
    q = q.copy()
    q.index = q.index.tz_convert(NY)
    return q


def intraday_days(q):
    """Per NY weekday: prices at 09:30 open, 10:00, 15:30 open, 16:00 (close of the 15:30 bar), bid and ask."""
    q = ny_frame(q)
    hm = q.index.strftime("%H:%M")
    day = q.index.normalize()

    def at(label, field):
        s = q[hm == label][field]
        s.index = s.index.normalize()
        return s
    D = pd.DataFrame({
        "o0930_b": at("09:30", "open_b"), "o0930_a": at("09:30", "open_a"),
        "c1000_b": at("09:30", "close_b"), "c1000_a": at("09:30", "close_a"),      # 09:30 bar closes 10:00
        "o1530_b": at("15:30", "open_b"), "o1530_a": at("15:30", "open_a"),
        "c1600_b": at("15:30", "close_b"), "c1600_a": at("15:30", "close_a"),      # 15:30 bar closes 16:00
    }).dropna()
    D = D[D.index.dayofweek < 5]
    return D


def mid(D, k):
    return (D[k + "_b"] + D[k + "_a"]) / 2


def imom(D, cost_mult=1.0):
    prev_close = mid(D, "c1600").shift(1)
    r1 = mid(D, "c1000") / prev_close - 1
    pos = np.sign(r1)
    gross = pos * (mid(D, "c1600") / mid(D, "o1530") - 1)
    # long: buy ask 15:30, sell bid 16:00; short: sell bid 15:30, buy ask 16:00
    long_net = D["c1600_b"] / D["o1530_a"] - 1
    short_net = -(D["c1600_a"] / D["o1530_b"] - 1)
    spread_cost = np.where(pos > 0, mid(D, "c1600") / mid(D, "o1530") - 1 - long_net,
                           np.where(pos < 0, -(mid(D, "c1600") / mid(D, "o1530") - 1) - short_net, 0.0))
    net = gross - cost_mult * spread_cost
    bh = mid(D, "c1600").pct_change()
    return pd.DataFrame({"gross": gross, "net": net, "pos": pos, "mkt": bh}).dropna()


def ovn(D, cost_mult=1.0):
    """Long 16:00 (buy ask) -> next 09:30 (sell bid); flat in the session."""
    gross = mid(D, "o0930") / mid(D, "c1600").shift(1) - 1
    net_1x = D["o0930_b"] / D["c1600_a"].shift(1) - 1
    net = gross - cost_mult * (gross - net_1x)
    bh = mid(D, "c1600").pct_change()
    return pd.DataFrame({"gross": gross, "net": net, "pos": 1.0, "mkt": bh}).dropna()


def fx_month_end():
    """Month-end mid, bid, ask per currency expressed as USD value of one unit (inverted for USDxxx)."""
    M, S = {}, {}
    for inst, sgn in FX.items():
        q = quotes(inst)
        m = q.groupby(q.index.tz_convert(None).to_period("M")).last()
        bid, ask = m["close_b"], m["close_a"]
        md = (bid + ask) / 2
        M[inst] = md if sgn > 0 else 1 / md
        S[inst] = (ask - bid) / md                      # proportional spread, same either way up
    M, S = pd.DataFrame(M), pd.DataFrame(S)
    M.index = M.index.to_timestamp("M")
    S.index = S.index.to_timestamp("M")
    return M, S


def fxmom(cost_mult=1.0):
    M, S = fx_month_end()
    r = M.pct_change()
    form = r.shift(1)                                    # last month's return, known at month start
    rk = form.rank(axis=1, method="first")
    k = rk.notna().sum(1)
    w = pd.DataFrame(0.0, index=r.index, columns=r.columns)
    w[rk.ge(k.values[:, None] - 2) & rk.notna()] = 1 / 3
    w[rk.le(3) & rk.notna()] = -1 / 3
    gross = (w * r).sum(1)
    turn = w.diff().abs().fillna(w.abs())                # units traded at the start of the month
    cost = (turn * S.shift(1) / 2).sum(1)                # half-spread per unit traded
    net = gross - cost_mult * cost
    dollar = -r.mean(1)                                   # long-USD basket return (dollar factor)
    out = pd.DataFrame({"gross": gross, "net": net, "dollar": dollar})
    return out[form.notna().sum(1) >= 9].dropna()


def to_monthly(x):
    return (1 + x).groupby(x.index.tz_localize(None).to_period("M") if x.index.tz is not None
                           else x.index.to_period("M")).prod().sub(1)


def registration_guard():
    reg = ["PREREG_BATCH2_v1.md", "rep/batch2.py", "rep/battery.py", "rep/published_b2.csv"]
    for f in reg:
        if not subprocess.run(["git", "-C", ROOT, "log", "--format=%H", "--", f], capture_output=True, text=True).stdout.strip():
            sys.exit(f"REFUSED: {f} not committed")
    if subprocess.run(["git", "-C", ROOT, "diff", "--quiet", "HEAD", "--"] + reg).returncode:
        sys.exit("REFUSED: registration files differ from HEAD")
    return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def judge(sid, out, stress, freq, pub):
    ann = np.sqrt(252 if freq == "d" else 12)
    is_a, is_b, oos_a = WIN[sid]
    idx = out.index.tz_localize(None) if getattr(out.index, "tz", None) is not None else out.index
    o = out.copy(); o.index = idx
    s = stress.copy(); s.index = idx
    oos, oos_s = o[o.index >= oos_a], s[s.index >= oos_a]
    row = dict(id=sid)
    if is_a:
        g = o.loc[is_a:is_b, "gross"]
        row["t_rep_is"] = round(B.tstat_mean(g), 2)
        mm = float((to_monthly(g) if freq == "d" else g).mean() * 100)
        row["reproduction"] = B.reproduction(row["t_rep_is"], mm, t_pub=pub.get("t_pub"), mean_pub=pub.get("mean_pub"))
    else:
        row["t_rep_is"], row["reproduction"] = np.nan, "UNVERIFIABLE"
    n_m = len(to_monthly(oos["net"])) if freq == "d" else len(oos)
    row.update(oos_months=n_m, oos_sr_net=round(B.sr(oos["net"]) * ann, 2),
               oos_sr_stress=round(B.sr(oos_s["net"]) * ann, 2))
    blks = (5, 21, 63) if freq == "d" else (3, 6, 12)
    x = oos["net"].values
    t1 = [B.mean_test(x, b, seed=7) for b in blks]
    row["p_mid"], row["T1"] = t1[1][0], all(lb > 0 for _, lb in t1)
    if sid == "FXMOM":
        t2 = [B.alpha_test(x, oos[["dollar"]].values, b, seed=11) for b in blks]
        row["shift_p"] = np.nan
    else:
        t2 = [B.sharpe_diff_test(x, oos["mkt"].values, b, seed=11) for b in blks]
        row["shift_p"] = (round(B.circular_shift_p(oos["pos"].values, oos["gross"].values * oos["pos"].values, 63, 5)[0], 4)
                          if sid == "IMOM" else np.nan)       # Addendum B2-1: no day-level timing in OVN
    row["T2"] = all(lb > 0 for _, lb in t2)
    m = to_monthly(oos["net"]) if freq == "d" else oos["net"]
    return row, m


def main():
    head = registration_guard()
    pub = pd.read_csv(os.path.join(ROOT, "rep", "published_b2.csv")).set_index("id")

    def P(i):
        r = pub.loc[i]
        return {"t_pub": None if pd.isna(r.t_pub) else float(r.t_pub),
                "mean_pub": None if pd.isna(r.mean_pub_pct_month) else float(r.mean_pub_pct_month)}
    D = intraday_days(quotes(IDX))
    rows, mon = [], {}
    for sid, f in (("IMOM", imom), ("OVN", ovn)):
        r, m = judge(sid, f(D), f(D, 2.0), "d", P(sid)); rows.append(r); mon[sid] = m
    r, m = judge("FXMOM", fxmom(), fxmom(2.0), "m", P("FXMOM")); rows.append(r); mon["FXMOM"] = m
    R = pd.DataFrame(rows).set_index("id")
    R["holm"] = B.holm(R["p_mid"].values)
    var_sr = float(pd.Series({k: B.sr(v) for k, v in mon.items()}).var(ddof=1))
    R["dsr_N28"] = [round(B.dsr(mon[i].values, 28, var_sr), 3) for i in R.index]
    R["dsr_N196633"] = [round(B.dsr(mon[i].values, 196633, var_sr), 3) for i in R.index]
    R["p_mid"] = R["p_mid"].round(4)

    def verdict(r):
        if r.reproduction == "NOT_REPRODUCED":
            return "NOT_REPRODUCED"
        if r.oos_months < MIN_OOS_M:
            return "UNDERPOWERED"
        shift_ok = pd.isna(r.shift_p) or r.shift_p < 0.05
        if r.T1 and r.T2 and r.holm and r.dsr_N28 >= 0.95 and shift_ok:
            return "PASS" + (" (exploratory)" if r.reproduction == "UNVERIFIABLE" else "")
        if r.T1 and r.holm and not r.T2:
            return "ATTRIBUTED"
        return "FAIL"
    R["verdict"] = R.apply(verdict, axis=1)
    out = os.path.join(ROOT, "results")
    R.to_csv(os.path.join(out, "batch2.csv"))
    with open(os.path.join(out, "TRIALS.jsonl"), "a") as fh:
        for i in R.index:
            fh.write(json.dumps({"id": i, "phase": "batch2_oos", "commit": head}) + "\n")
    from .run_batch1 import md_table
    md = [f"# Batch 2 results (registration commit {head[:10]})", "", md_table(R)]
    open(os.path.join(out, "BATCH2_RESULTS.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


def manifest():
    m = {os.path.basename(f): hashlib.sha256(open(f, "rb").read()).hexdigest() for f in sorted(glob.glob(os.path.join(RAW, "*.csv")))}
    json.dump(m, open(os.path.join(ROOT, "data", "b2", "MANIFEST.json"), "w"), indent=1)
    return m


if __name__ == "__main__":
    main()
