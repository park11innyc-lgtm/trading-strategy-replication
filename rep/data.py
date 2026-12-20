"""Ken French data library: fetch, parse, split into dev (<= DEV_END) and sealed holdout (HOLD_START..HOLD_END).
Nothing after HOLD_END is ever written to disk (keeps the Markets KISS window, 2023-01 onward, unread).
The study-1 loader can only see dev files. The holdout loader needs HOLDOUT_UNLOCK holding a commit hash of
PREREG_STUDY2 that exists in this repo's git history."""
import hashlib, io, json, os, re, subprocess, zipfile
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")          # gitignored; deleted after split
DEV = os.path.join(ROOT, "data", "dev")
HOLD = os.path.join(ROOT, "data", "holdout_sealed")
DEV_END = pd.Timestamp("2012-12-31")
HOLD_START, HOLD_END = pd.Timestamp("2013-01-01"), pd.Timestamp("2022-12-31")
BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{}_CSV.zip"

FILES = ["F-F_Research_Data_Factors", "F-F_Research_Data_Factors_daily", "F-F_Momentum_Factor",
         "F-F_ST_Reversal_Factor", "Portfolios_Formed_on_ME", "Portfolios_Formed_on_BE-ME",
         "10_Portfolios_Prior_12_2", "10_Portfolios_Prior_1_0", "10_Portfolios_Prior_60_13",
         "Portfolios_Formed_on_OP", "Portfolios_Formed_on_INV", "Portfolios_Formed_on_AC",
         "Portfolios_Formed_on_NI", "Portfolios_Formed_on_BETA", "Portfolios_Formed_on_RESVAR",
         "Portfolios_Formed_on_E-P"]


def parse_french(text):
    """First table of a French CSV (value-weighted monthly block for portfolio files; the factor table for
    factor files). Returns DataFrame indexed by period-end Timestamp, decimal returns, -99.99 -> NaN."""
    lines = text.splitlines()
    i = next(k for k, l in enumerate(lines) if re.match(r"^\s*,", l))  # header row starts with a comma
    header = [h.strip() for h in lines[i].split(",")]
    rows = []
    for l in lines[i + 1:]:
        parts = [p.strip() for p in l.split(",")]
        if not parts or not re.fullmatch(r"\d{6}|\d{8}", parts[0] or ""):
            break
        rows.append(parts)
    df = pd.DataFrame(rows, columns=header[:len(rows[0])]).rename(columns={"": "date"})
    d = df.pop("date")
    if len(d.iloc[0]) == 6:
        idx = pd.to_datetime(d, format="%Y%m") + pd.offsets.MonthEnd(0)
    else:
        idx = pd.to_datetime(d, format="%Y%m%d")
    df = df.apply(pd.to_numeric, errors="coerce").replace(-99.99, float("nan")).replace(-999, float("nan")) / 100.0
    df.index = idx
    return df


def fetch_and_split():
    """Download every file, split, write sha256 manifest, delete raw. Run once."""
    import urllib.request
    os.makedirs(RAW, exist_ok=True); os.makedirs(DEV, exist_ok=True); os.makedirs(HOLD, exist_ok=True)
    manifest = {}
    for name in FILES:
        raw = urllib.request.urlopen(BASE.format(name), timeout=60).read()
        manifest[name] = {"zip_sha256": hashlib.sha256(raw).hexdigest()}
        z = zipfile.ZipFile(io.BytesIO(raw))
        text = z.read(z.namelist()[0]).decode("latin-1")
        df = parse_french(text)
        dev = df[df.index <= DEV_END]
        hold = df[(df.index >= HOLD_START) & (df.index <= HOLD_END)]
        dev.to_csv(os.path.join(DEV, name + ".csv"))
        hp = os.path.join(HOLD, name + ".csv")
        hold.to_csv(hp)
        manifest[name].update(dev_rows=len(dev), dev_first=str(dev.index.min().date()),
                              hold_rows=len(hold), hold_sha256=hashlib.sha256(open(hp, "rb").read()).hexdigest(),
                              source_last=str(df.index.max().date()))
    json.dump(manifest, open(os.path.join(ROOT, "data", "MANIFEST.json"), "w"), indent=1)
    return manifest


def load_dev(name):
    df = pd.read_csv(os.path.join(DEV, name + ".csv"), index_col=0, parse_dates=True)
    assert df.index.max() <= DEV_END, "dev file contains post-2012 rows"
    return df


def load_holdout(name):
    unlock = os.path.join(ROOT, "HOLDOUT_UNLOCK")
    if not os.path.exists(unlock):
        raise PermissionError("sealed holdout: no HOLDOUT_UNLOCK (study-2 prereg commit hash) present")
    h = open(unlock).read().strip()
    msg = subprocess.run(["git", "-C", ROOT, "show", "--name-only", "--format=%s", h],
                         capture_output=True, text=True)
    if msg.returncode != 0 or "PREREG_STUDY2" not in msg.stdout:
        raise PermissionError(f"HOLDOUT_UNLOCK {h} is not a commit that adds PREREG_STUDY2")
    df = pd.read_csv(os.path.join(HOLD, name + ".csv"), index_col=0, parse_dates=True)
    assert df.index.max() <= HOLD_END, "holdout file reaches into the KISS window"
    return df
