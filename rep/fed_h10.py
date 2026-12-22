"""Federal Reserve H.10 daily noon buying rates (public domain; cite the Board of Governors).
Writes USD value of one unit per currency to data/h10/fx_daily.csv, nothing after 2022-12-31.
Pre-1999 euro = Deutsche mark at the fixed 1.95583 DM/EUR conversion rate."""
import hashlib, html, json, os, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "h10")
BASE = "https://www.federalreserve.gov/releases/h10/hist/{}.htm"
END = pd.Timestamp("2022-12-31")
ERAS = ("dat89", "dat96", "dat00")
USD_PER_UNIT = {"uk", "al", "nz", "eu"}                       # the rest are units per USD
CODES = {"GBP": "uk", "AUD": "al", "NZD": "nz", "JPY": "ja", "CHF": "sz", "CAD": "ca", "NOK": "no", "SEK": "sd"}
DEM_PER_EUR = 1.95583


def parse(text):
    """Rows of (date, rate). Two-digit years: 71-99 -> 19xx, else 20xx. ND -> dropped."""
    rows = {}
    for th, td in re.findall(r"(?is)<th[^>]*>((?:(?!</th>).)*)</th>\s*<td[^>]*>(.*?)</td>", text):
        c = lambda s: re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", "", s)).replace("\xa0", ""))
        m = re.fullmatch(r"(\d{1,2})-([A-Za-z]{3})-(\d{2})", c(th))
        if not m:
            continue
        y = int(m[3]); y += 1900 if y >= 70 else 2000
        try:
            rows[pd.Timestamp(f"{m[1]} {m[2]} {y}")] = float(c(td))
        except ValueError:
            pass
    return pd.Series(rows, dtype=float).sort_index()


def get(name):
    r = urllib.request.Request(BASE.format(name), headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(r, timeout=30).read()


def fetch():
    os.makedirs(OUT, exist_ok=True)
    names = [f"{e}_{c}" for c in CODES.values() for e in ERAS] + ["dat89_ge", "dat96_ge", "dat00_eu"]
    with ThreadPoolExecutor(6) as ex:
        raw = dict(zip(names, ex.map(get, names)))
    S = {n: parse(b.decode("latin-1")) for n, b in raw.items()}
    S = {n: s[s.index <= END] for n, s in S.items()}
    usd = {}
    for ccy, code in CODES.items():
        s = pd.concat([S[f"{e}_{code}"] for e in ERAS])
        s = s[~s.index.duplicated(keep="last")].sort_index()
        usd[ccy] = s if code in USD_PER_UNIT else 1 / s
    dem = pd.concat([S["dat89_ge"], S["dat96_ge"]])
    dem = dem[dem.index < "1999-01-01"]
    eur = S["dat00_eu"]
    try:                                                      # 1999 euro page
        e99 = parse(get("dat96_eu").decode("latin-1")); eur = pd.concat([e99, eur])
    except Exception:
        pass
    usd["EUR"] = pd.concat([DEM_PER_EUR / dem, eur[~eur.index.duplicated()]]).sort_index()
    df = pd.DataFrame(usd).sort_index()
    df.to_csv(os.path.join(OUT, "fx_daily.csv"), index_label="date")
    man = {"source": BASE, "pages_sha256": {n: hashlib.sha256(b).hexdigest() for n, b in raw.items()},
           "fx_daily_sha256": hashlib.sha256(open(os.path.join(OUT, "fx_daily.csv"), "rb").read()).hexdigest()}
    json.dump(man, open(os.path.join(OUT, "MANIFEST.json"), "w"), indent=1)
    return df


if __name__ == "__main__":
    d = fetch()
    for c in d:
        s = d[c].dropna()
        gap = s.index.to_series().diff().dt.days.max()
        print(c, s.index[0].date(), s.index[-1].date(), len(s), "max gap days", int(gap),
              "max 1d ratio", round((s / s.shift()).max(), 3), round((s / s.shift()).min(), 3))
