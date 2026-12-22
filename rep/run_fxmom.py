"""FXMOM on Federal Reserve H.10 rates (PREREG_BATCH2_v1.md, Addendum B2-2). Reuses rep.batch2 rules."""
import json, os, subprocess, sys
import numpy as np, pandas as pd
from . import batch2 as B2, battery as B

ROOT = B2.ROOT
SPREAD = 0.0006                                   # full spread: 3 bps per unit traded; stress = 2x
FAMILY, N_DSR = 3, 28
REG = ["PREREG_BATCH2_v1.md", "rep/batch2.py", "rep/battery.py", "rep/run_fxmom.py", "rep/fed_h10.py",
       "rep/published_b2.csv", "data/h10/MANIFEST.json"]


def month_end():
    d = pd.read_csv(os.path.join(ROOT, "data", "h10", "fx_daily.csv"), index_col=0, parse_dates=True)
    assert d.index.max() <= pd.Timestamp("2022-12-31")
    M = d.groupby(d.index.to_period("M")).last()
    M.index = M.index.to_timestamp("M")
    return M, pd.DataFrame(SPREAD, index=M.index, columns=M.columns)


def guard():
    for f in REG:
        if subprocess.run(["git", "-C", ROOT, "ls-files", "--error-unmatch", f], capture_output=True).returncode:
            sys.exit(f"REFUSED: {f} not committed")
    if subprocess.run(["git", "-C", ROOT, "diff", "--quiet", "HEAD", "--"] + REG).returncode:
        sys.exit("REFUSED: registration files differ from HEAD")
    return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def verdict(row, m):
    row["holm"] = bool(row["p_mid"] <= 0.05 / FAMILY)
    row["dsr"] = round(B.dsr(m.values, N_DSR, 1 / len(m)), 3)
    if row["reproduction"] == "NOT_REPRODUCED":
        return "NOT_REPRODUCED"
    if row["oos_months"] < 60:
        return "UNDERPOWERED"
    if row["T1"] and row["T2"] and row["holm"] and row["dsr"] >= 0.95:
        return "PASS"
    return "ATTRIBUTED" if row["T1"] and row["holm"] and not row["T2"] else "FAIL"


def main():
    head = guard()
    B2.fx_month_end = month_end
    B2.WIN["FXMOM"] = ("1976-01-01", "2010-01-31", "2011-01-01")
    p = pd.read_csv(os.path.join(ROOT, "rep", "published_b2.csv")).set_index("id").loc["FXMOM"]
    out, st = B2.fxmom(), B2.fxmom(2.0)
    row, m = B2.judge("FXMOM", out, st, "m", {"t_pub": float(p.t_pub), "mean_pub": float(p.mean_pub_pct_month)})
    is_ = out.loc["1976-01-01":"2010-01-31", "gross"]; oos = out.loc["2011-01-01":]
    row.update(is_months=len(is_), is_mean_pct=round(is_.mean() * 100, 3), is_sr_gross=round(B.sr(is_) * 12 ** .5, 2),
               oos_mean_gross_pct=round(oos["gross"].mean() * 100, 3), oos_mean_net_pct=round(oos["net"].mean() * 100, 3))
    row["verdict"] = verdict(row, m)
    row = {k: (v.item() if hasattr(v, "item") else v) for k, v in row.items()}
    res = os.path.join(ROOT, "results")
    json.dump({"commit": head, **row}, open(os.path.join(res, "batch2_fxmom.json"), "w"), indent=1)
    with open(os.path.join(res, "TRIALS.jsonl"), "a") as f:
        f.write(json.dumps({"id": "FXMOM", "phase": "batch2_oos", "commit": head}) + "\n")
    print(json.dumps(row, indent=1))


if __name__ == "__main__":
    main()
