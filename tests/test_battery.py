"""Known-answer checks on synthetic data only (no market data touched)."""
import os, sys
import numpy as np, pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rep import battery as B, data as D


def test_noise_false_positive_rate():
    rng = np.random.default_rng(1)
    hits = 0
    for i in range(60):
        x = rng.normal(0, 0.04, 240)
        p, lb = B.mean_test(x, 6, n=400, seed=i)
        hits += lb > 0
    assert hits <= 8          # ~5% expected; 8/60 is a loose binomial ceiling


def test_noise_batch_never_survives_holm():
    rng = np.random.default_rng(2)
    ps = [B.mean_test(rng.normal(0, 0.04, 240), 6, n=400, seed=i)[0] for i in range(17)]
    assert not B.holm(ps).any()


def test_planted_edge_passes():
    rng = np.random.default_rng(3)
    m = rng.normal(0.005, 0.045, 240)
    x = rng.normal(0.01155, 0.04, 240)                     # annualized Sharpe ~1.0
    for blk in (3, 6, 12):
        assert B.mean_test(x, blk, n=800)[1] > 0
        assert B.alpha_test(x, m[:, None], blk, n=800)[1] > 0


def test_shift_null_kills_static_exposure_and_finds_timing():
    rng = np.random.default_rng(4)
    r = rng.normal(0.005, 0.04, 600)
    always = np.ones(600)                                  # no timing: p must be large
    assert B.circular_shift_p(always, r, 12)[0] > 0.5
    regime = np.repeat(rng.integers(0, 2, 60), 10).astype(float)
    r2 = np.where(regime == 1, rng.normal(0.02, 0.03, 600), rng.normal(-0.02, 0.03, 600))
    assert B.circular_shift_p(regime, r2, 12)[0] < 0.05    # real timing: p small


def test_holm_and_dsr():
    assert B.holm([0.001, 0.02, 0.04]).tolist() == [True, True, True]
    assert B.holm([0.02, 0.02, 0.02]).tolist() == [False, False, False]
    rng = np.random.default_rng(5)
    noise = rng.normal(0, 0.04, 240)
    assert B.dsr(noise, 100, 0.01) < 0.95


def test_reproduction_rules():
    assert B.reproduction(3.0, 0.8, t_pub=3.07) == "REPRODUCED"
    assert B.reproduction(1.2, 0.3, t_pub=3.07) == "PARTIAL"
    assert B.reproduction(-0.5, -0.1, t_pub=3.07) == "NOT_REPRODUCED"
    assert B.reproduction(2.5, 0.9, mean_pub=1.53) == "REPRODUCED"
    assert B.reproduction(2.5, 0.5, mean_pub=1.53) == "PARTIAL"
    assert B.reproduction(4.0, 1.0) == "UNVERIFIABLE"


def test_holdout_locked(tmp_path, monkeypatch):
    monkeypatch.setattr(D, "ROOT", str(tmp_path))
    with pytest.raises(PermissionError):
        D.load_holdout("F-F_Research_Data_Factors")


def test_parse_french():
    txt = ("This file was created ...\n\n,Mkt-RF,SMB,HML,RF\n192607,    2.89,   -2.55,   -2.39,    0.22\n"
           "192608,    2.64,   -1.14,    3.81,    0.25\n\n Annual Factors: January-December \n,Mkt-RF\n1927, 1\n")
    df = D.parse_french(txt)
    assert len(df) == 2 and abs(df["Mkt-RF"].iloc[0] - 0.0289) < 1e-12
    assert str(df.index[0].date()) == "1926-07-31"
