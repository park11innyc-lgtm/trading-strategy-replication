"""Batch-1 strategy registry (frozen by PREREG_STUDY1_v1). Each entry maps a published strategy onto the
Ken French library. Windows are the original papers' samples, clipped to what the French file holds.
kind: 'ls' = long-short decile/quintile spread, monthly, value-weighted extremes;
      'bab' = low-minus-high beta, each leg scaled to beta 1 with trailing-60m betas (no look-ahead);
      'tm' = monthly market timing; 'td' = daily market timing."""
import numpy as np, pandas as pd
from .data import load_dev

C_LS = {"base": 0.0025, "stress": 0.0050}   # one-way cost per unit traded, long-short legs
C_TM = {"base": 0.0010, "stress": 0.0025}   # one-way cost per switch, market timing
TURN = {"low": 0.10, "mid": 0.35, "high": 1.00}  # monthly one-way turnover per leg

S = [
 dict(id="SIZE", kind="ls", file="Portfolios_Formed_on_ME", long="Lo", short="Hi", turn="low",
      cite="Banz (1981) JFE", is_start="1936-01", is_end="1975-12", pub=1981),
 dict(id="VALUE", kind="ls", file="Portfolios_Formed_on_BE-ME", long="Hi", short="Lo", turn="low",
      cite="Fama & French (1992) JF", is_start="1963-07", is_end="1990-12", pub=1992),
 dict(id="MOM", kind="ls", file="10_Portfolios_Prior_12_2", long="Hi", short="Lo", turn="mid",
      cite="Jegadeesh & Titman (1993) JF", is_start="1965-01", is_end="1989-12", pub=1993),
 dict(id="STREV", kind="ls", file="10_Portfolios_Prior_1_0", long="Lo", short="Hi", turn="high",
      cite="Jegadeesh (1990) JF", is_start="1934-01", is_end="1987-12", pub=1990),
 dict(id="LTREV", kind="ls", file="10_Portfolios_Prior_60_13", long="Lo", short="Hi", turn="low",
      cite="De Bondt & Thaler (1985) JF", is_start="1926-07", is_end="1982-12", pub=1985),
 dict(id="PROF", kind="ls", file="Portfolios_Formed_on_OP", long="Hi", short="Lo", turn="low",
      cite="Novy-Marx (2013) JFE (proxy: French operating profitability)", is_start="1963-07", is_end="2010-12", pub=2013),
 dict(id="ASSETG", kind="ls", file="Portfolios_Formed_on_INV", long="Lo", short="Hi", turn="low",
      cite="Cooper, Gulen & Schill (2008) JF", is_start="1968-07", is_end="2003-12", pub=2008),
 dict(id="ACCR", kind="ls", file="Portfolios_Formed_on_AC", long="Lo", short="Hi", turn="low",
      cite="Sloan (1996) TAR", is_start="1963-07", is_end="1991-12", pub=1996),
 dict(id="NSI", kind="ls", file="Portfolios_Formed_on_NI", long="Lo", short="Hi", turn="low",
      cite="Pontiff & Woodgate (2008) JF", is_start="1970-01", is_end="2003-12", pub=2008),
 dict(id="LOWBETA", kind="bab", file="Portfolios_Formed_on_BETA", long="Lo", short="Hi", turn="mid",
      cite="Black, Jensen & Scholes (1972); Frazzini & Pedersen (2014) JFE", is_start="1931-01", is_end="1965-12", pub=1972,
      skip="Addendum 1: French beta portfolios start 1963-07; with 36-60m trailing betas the IS window has no usable months"),
 dict(id="IVOL", kind="ls", file="Portfolios_Formed_on_RESVAR", long="Lo", short="Hi", turn="mid",
      cite="Ang, Hodrick, Xing & Zhang (2006) JF", is_start="1963-07", is_end="2000-12", pub=2006),
 dict(id="EP", kind="ls", file="Portfolios_Formed_on_E-P", long="Hi", short="Lo", turn="low",
      cite="Basu (1977) JF", is_start="1957-04", is_end="1971-03", pub=1977),
 dict(id="SMA10", kind="tm", rule="sma10",
      cite="Faber (2007) JWM", is_start="1973-01", is_end="2005-12", pub=2007),
 dict(id="HALLOWEEN", kind="tm", rule="halloween",
      cite="Bouman & Jacobsen (2002) AER", is_start="1970-01", is_end="1998-08", pub=2002),
 dict(id="TSMOM", kind="tm", rule="tsmom12",
      cite="Moskowitz, Ooi & Pedersen (2012) JFE (single-asset US equity version)", is_start="1985-01", is_end="2009-12", pub=2012),
 dict(id="TOM", kind="td", rule="tom",
      cite="Ariel (1987) JFE; Lakonishok & Smidt (1988) RFS", is_start="1963-01", is_end="1981-12", pub=1987),
 dict(id="MONDAY", kind="td", rule="nomonday",
      cite="French (1980) JFE", is_start="1953-01", is_end="1977-12", pub=1980),
]
BY_ID = {s["id"]: s for s in S}


def _col(df, side):
    for pat in ([f"{side} 10", f"{side} PRIOR"], [f"{side} 20"], [f"{side} 30"]):
        for c in pat:
            if c in df.columns:
                return c
    raise KeyError(f"no {side} column in {list(df.columns)}")


def factors_m():
    f = load_dev("F-F_Research_Data_Factors")
    f = f.join(load_dev("F-F_Momentum_Factor"), how="left").join(load_dev("F-F_ST_Reversal_Factor"), how="left")
    f.columns = [c.strip() for c in f.columns]
    return f


def factors_d():
    return load_dev("F-F_Research_Data_Factors_daily")


def build(s, cost="base"):
    """Returns DataFrame with columns gross, net (excess returns), pos (timing only), monthly index for
    ls/bab/tm, daily for td. Also returns the legs used, for the audit trail."""
    if s["kind"] in ("ls", "bab"):
        P = load_dev(s["file"])
        lc, sc = _col(P, s["long"]), _col(P, s["short"])
        if s["kind"] == "ls":
            g = P[lc] - P[sc]
        else:
            f = factors_m()
            rl, rh, m = P[lc] - f["RF"], P[sc] - f["RF"], f["Mkt-RF"]

            def beta(r):
                cov = r.rolling(60, min_periods=36).cov(m)
                b = cov / m.rolling(60, min_periods=36).var()
                return b.clip(0.25, 3.0).shift(1)  # known at start of month; clip guards near-zero betas
            g = rl / beta(rl) - rh / beta(rh)
        tc = 2 * TURN[s["turn"]] * C_LS[cost]
        out = pd.DataFrame({"gross": g, "net": g - tc}).dropna()
        return out, (lc, sc)
    if s["kind"] == "tm":
        f = factors_m()
        mx, rf = f["Mkt-RF"], f["RF"]
        price = (1 + mx + rf).cumprod()
        if s["rule"] == "sma10":
            pos = (price > price.rolling(10).mean()).astype(float).shift(1)
        elif s["rule"] == "halloween":
            pos = pd.Series(np.where(mx.index.month.isin([11, 12, 1, 2, 3, 4]), 1.0, 0.0), index=mx.index)
        elif s["rule"] == "tsmom12":
            pos = np.sign(mx.rolling(12).sum()).shift(1)
        g = pos * mx
        net = g - pos.diff().abs().fillna(0) * C_TM[cost]
        out = pd.DataFrame({"gross": g, "net": net, "pos": pos, "mkt": mx}).dropna()
        return out, ("Mkt-RF",)
    if s["kind"] == "td":
        d = factors_d()
        mx = d["Mkt-RF"]
        idx = mx.index
        if s["rule"] == "tom":
            month = idx.to_period("M")
            k = pd.Series(range(len(idx)), index=idx)
            first = k.groupby(month).transform("min")
            last = k.groupby(month).transform("max")
            pos = ((k - first < 3) | (k == last)).astype(float)   # days -1..+3 around the turn
        else:
            pos = pd.Series((idx.dayofweek != 0).astype(float), index=idx)
        g = pos * mx
        net = g - pos.diff().abs().fillna(0) * C_TM[cost]
        out = pd.DataFrame({"gross": g, "net": net, "pos": pos, "mkt": mx}).dropna()
        return out, ("Mkt-RF daily",)
    raise ValueError(s["kind"])
