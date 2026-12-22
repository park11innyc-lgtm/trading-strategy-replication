import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rep import fed_h10 as H, batch2 as B2, battery as B, run_fxmom as R


def test_parse_both_page_formats():
    new = '<tr><th id="r1" headers="a1"> 3-JAN-00 </th>\n<td headers="a2"> 1.0155 </td></tr><tr><th> 4-JAN-00 </th><td> ND </td></tr>'
    old = '<tr><th axis="Date">&nbsp;4-<ABBR title="January">Jan-</ABBR>71&nbsp;</th><td>&nbsp;&nbsp;3.6434&nbsp;</td></tr>'
    a, b = H.parse(new), H.parse(old)
    assert list(a.items()) == [(pd.Timestamp("2000-01-03"), 1.0155)]
    assert list(b.items()) == [(pd.Timestamp("1971-01-04"), 3.6434)]


def frame(phi, seed):
    rng = np.random.default_rng(seed); idx = pd.date_range("1975-12-31", "2022-12-31", freq="ME")
    r = np.zeros((len(idx), 9))
    for t in range(1, len(idx)):
        r[t] = phi * r[t - 1] + rng.normal(0, .03, 9)
    M = pd.DataFrame(np.cumprod(1 + r, 0), index=idx, columns=[f"c{i}" for i in range(9)])
    return M, pd.DataFrame(R.SPREAD, index=idx, columns=M.columns)


def run(monkeypatch, phi, seed):
    monkeypatch.setattr(B2, "fx_month_end", lambda: frame(phi, seed))
    monkeypatch.setitem(B2.WIN, "FXMOM", ("1976-01-01", "2010-01-31", "2011-01-01"))
    row, m = B2.judge("FXMOM", B2.fxmom(), B2.fxmom(2.0), "m", {"t_pub": 5.31, "mean_pub": .788})
    return row, R.verdict(row, m)


def test_planted_momentum_passes_and_noise_does_not(monkeypatch):
    assert run(monkeypatch, 0.4, 1)[1] == "PASS"
    assert all(run(monkeypatch, 0.0, s)[1] != "PASS" for s in range(2, 5))


def test_no_lookahead(monkeypatch):
    M, S = frame(0.0, 9); monkeypatch.setattr(B2, "fx_month_end", lambda: (M, S)); a = B2.fxmom()
    M2 = M.copy(); M2.iloc[-1] *= np.linspace(.5, 2, 9)          # shock only the last month
    monkeypatch.setattr(B2, "fx_month_end", lambda: (M2, S)); b = B2.fxmom()
    pd.testing.assert_frame_equal(a.iloc[:-1], b.iloc[:-1])
