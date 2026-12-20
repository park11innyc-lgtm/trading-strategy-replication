"""Known-answer tests for batch 2 on synthetic 30-minute and daily bid/ask bars (no real data)."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rep import batch2 as B2, battery as B


def write_bars(raw, inst, tf, idx, mid, spread):
    for side, sgn in (("bid", -1), ("ask", 1)):
        px = mid * (1 + sgn * spread / 2)
        o = np.r_[px[0], px[:-1]]
        pd.DataFrame({"timestamp": (idx - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1ms"), "open": o, "high": np.maximum(o, px), "low": np.minimum(o, px),
                      "close": px}).to_csv(os.path.join(raw, f"{inst}-{tf}-{side}-x-y.csv"), index=False)


def make_index(raw, beta, seed=0, days=900):
    """30-min USA500 bars, 24h. The last half-hour return = beta * the morning return + noise."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2011-01-03", periods=days * 48, freq="30min", tz="UTC")
    ny = idx.tz_convert("America/New_York")
    r = rng.normal(0, 0.001, len(idx))
    hm = ny.strftime("%H:%M").values
    morning = 0.0
    for i in range(len(idx)):
        if hm[i] == "09:30":
            morning = r[i]                                # the 09:30-10:00 bar return
        if hm[i] == "15:30":
            r[i] = beta * morning * 3 + rng.normal(0, 0.0005)
    mid = 4000 * np.cumprod(1 + r)
    write_bars(raw, "usa500idxusd", "m30", idx, mid, 0.0001)
    return idx


def test_dst_alignment(tmp_path, monkeypatch):
    monkeypatch.setattr(B2, "RAW", str(tmp_path))
    make_index(str(tmp_path), 0.0, days=200)
    D = B2.intraday_days(B2.quotes("usa500idxusd"))
    # January (EST): 09:30 NY = 14:30 UTC; July (EDT): 13:30 UTC. Both must map to a 09:30 row.
    assert any(d.month == 1 for d in D.index) and any(d.month == 6 for d in D.index)
    assert len(D) > 100


def test_imom_planted_and_noise(tmp_path, monkeypatch):
    monkeypatch.setattr(B2, "RAW", str(tmp_path))
    make_index(str(tmp_path), 1.0, seed=1)
    D = B2.intraday_days(B2.quotes("usa500idxusd"))
    x = B2.imom(D)
    assert B.sr(x["gross"]) > 0.05 and B.mean_test(x["gross"].values, 21, n=400)[1] > 0
    sp, _ = B.circular_shift_p(x["pos"].values, (x["gross"] * x["pos"]).values, 63, 5)
    assert sp < 0.05
    assert (x["gross"] - x["net"]).mean() > 0           # spread is charged


def test_imom_noise_not_significant(tmp_path, monkeypatch):
    monkeypatch.setattr(B2, "RAW", str(tmp_path))
    make_index(str(tmp_path), 0.0, seed=2)
    x = B2.imom(B2.intraday_days(B2.quotes("usa500idxusd")))
    assert B.mean_test(x["net"].values, 21, n=400)[1] <= 0


def test_ovn_cost_and_sign(tmp_path, monkeypatch):
    monkeypatch.setattr(B2, "RAW", str(tmp_path))
    make_index(str(tmp_path), 0.0, seed=3, days=200)
    D = B2.intraday_days(B2.quotes("usa500idxusd"))
    o, o2 = B2.ovn(D), B2.ovn(D, 2.0)
    assert (o["net"] < o["gross"]).all() and (o2["net"] < o["net"]).all()


def test_fxmom_weights_and_inversion(tmp_path, monkeypatch):
    monkeypatch.setattr(B2, "RAW", str(tmp_path))
    rng = np.random.default_rng(4)
    idx = pd.date_range("2003-01-01", "2006-12-31", freq="D", tz="UTC")
    for inst in B2.FX:
        mid = np.cumprod(1 + rng.normal(0, 0.006, len(idx)))
        write_bars(str(tmp_path), inst, "d1", idx, mid, 0.0002)
    M, S = B2.fx_month_end()
    q = B2.quotes("usdjpy")
    last = (q["close_b"].iloc[-1] + q["close_a"].iloc[-1]) / 2
    assert abs(M["usdjpy"].iloc[-1] - 1 / last) < 1e-12   # USDxxx inverted to USD per unit
    out = B2.fxmom()
    assert len(out) > 30 and (out["gross"] - out["net"]).mean() > 0
