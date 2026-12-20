"""Study-1 battery for return streams (monthly or daily), following the model-wringer pattern:
no-skill null (block bootstrap; circular-shift for timing rules), free baselines, costs (applied upstream),
date-block bootstrap CIs at several block lengths, Holm across the batch, Deflated Sharpe with N from the ledger.
PSR/DSR formulas copied from live-paper-lab/lab/stats.py (Bailey & Lopez de Prado 2012, 2014)."""
import numpy as np, pandas as pd
from scipy import stats as st

EULER = 0.5772156649


# ---------- Sharpe family ----------
def sr(x):
    x = np.asarray(x, float)
    s = x.std(ddof=1)
    return 0.0 if len(x) < 2 or s == 0 else x.mean() / s


def psr(x, sr0=0.0):
    x = np.asarray(x, float)
    T = len(x)
    if T < 3:
        return float("nan")
    s = sr(x)
    g3, g4 = st.skew(x), st.kurtosis(x, fisher=False)
    den = np.sqrt(max(1e-12, 1 - g3 * s + (g4 - 1) / 4 * s * s))
    return float(st.norm.cdf((s - sr0) * np.sqrt(T - 1) / den))


def expected_max_sr(n_trials, var_sr):
    if n_trials <= 1:
        return 0.0
    return float(np.sqrt(var_sr) * ((1 - EULER) * st.norm.ppf(1 - 1 / n_trials)
                                    + EULER * st.norm.ppf(1 - 1 / (n_trials * np.e))))


def dsr(x, n_trials, var_sr):
    return psr(x, expected_max_sr(n_trials, var_sr))


# ---------- date-block bootstrap ----------
def _block_idx(T, block, rng):
    """Circular block bootstrap indices of length T."""
    nb = int(np.ceil(T / block))
    starts = rng.integers(0, T, nb)
    idx = (starts[:, None] + np.arange(block)[None, :]) % T
    return idx.ravel()[:T]


def block_boot(fn, arrays, block, n=2000, seed=0):
    """Distribution of fn(*resampled arrays); all arrays resampled with the SAME date blocks."""
    rng = np.random.default_rng(seed)
    T = len(arrays[0])
    out = np.empty(n)
    for i in range(n):
        ix = _block_idx(T, block, rng)
        out[i] = fn(*[a[ix] for a in arrays])
    return out


def mean_test(x, block, n=2000, seed=0):
    """One-sided test of mean > 0. Null distribution = bootstrap of the CENTERED series (no-skill null).
    Returns (p_value, lower 95% one-sided bound of the mean)."""
    x = np.asarray(x, float)
    xc = x - x.mean()
    null = block_boot(lambda a: a.mean(), [xc], block, n, seed)
    p = (1 + np.sum(null >= x.mean())) / (n + 1)
    boot = block_boot(lambda a: a.mean(), [x], block, n, seed + 1)
    return float(p), float(np.quantile(boot, 0.05))


def alpha_test(y, X, block, n=2000, seed=0):
    """Intercept of OLS y ~ 1 + X; lower 95% one-sided bootstrap bound (pairs block bootstrap)."""
    y = np.asarray(y, float)
    X = np.column_stack([np.ones(len(y)), np.asarray(X, float)])

    def a(yy, XX):
        return np.linalg.lstsq(XX, yy, rcond=None)[0][0]
    est = a(y, X)
    boot = block_boot(a, [y, X], block, n, seed)
    return float(est), float(np.quantile(boot, 0.05))


def sharpe_diff_test(x, b, block, n=2000, seed=0):
    """Paired Sharpe(x) - Sharpe(b) on the same dates; lower 95% one-sided bound."""
    x, b = np.asarray(x, float), np.asarray(b, float)
    est = sr(x) - sr(b)
    boot = block_boot(lambda u, v: sr(u) - sr(v), [x, b], block, n, seed)
    return float(est), float(np.quantile(boot, 0.05))


def circular_shift_p(signal, mkt_excess, min_shift, stride=1):
    """Timing-rule null: shift the position (0/1 or -1/+1) against market excess returns by every lag;
    p = share of shifted Sharpes >= actual. Keeps the signal's own exposure and persistence, destroys
    its timing. Cash earns rf, i.e. zero excess. Gross of costs (costs do not depend on the shift)."""
    signal, mkt_excess = np.asarray(signal, float), np.asarray(mkt_excess, float)
    T = len(mkt_excess)
    actual = sr(signal * mkt_excess)
    shifts = range(min_shift, T - min_shift, stride)
    vals = np.array([sr(np.roll(signal, k) * mkt_excess) for k in shifts])
    return float((1 + np.sum(vals >= actual)) / (len(vals) + 1)), float(actual)


# ---------- multiple testing ----------
def holm(pvals, alpha=0.05):
    """Holm-Bonferroni step-down; returns boolean reject array in input order."""
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    m = len(p)
    reject = np.zeros(m, bool)
    for rank, i in enumerate(order):
        if p[i] <= alpha / (m - rank):
            reject[i] = True
        else:
            break
    return reject


# ---------- reproduction check ----------
def tstat_mean(x):
    x = np.asarray(x, float)
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def _nan(v):
    return v is None or (isinstance(v, float) and np.isnan(v))


def reproduction(t_rep, mean_rep, t_pub=None, mean_pub=None):
    """Pre-registered tolerance (PREREG_STUDY1_v1 §4). Published figures are signed in the strategy's
    long-minus-short direction, so a positive published effect is the claim being reproduced.
    Rule A (published t available): REPRODUCED if t_rep >= 2 and t_rep >= 0.5 * t_pub.
    Rule B (only published mean available): REPRODUCED if t_rep >= 2 and mean_rep >= 0.5 * mean_pub.
    PARTIAL if t_rep >= 1 (right sign, weaker). NOT_REPRODUCED otherwise.
    UNVERIFIABLE if no primary-source figure was recorded before the run."""
    if _nan(t_pub) and _nan(mean_pub):
        return "UNVERIFIABLE"
    ok = t_rep >= 0.5 * t_pub if not _nan(t_pub) else mean_rep >= 0.5 * mean_pub
    if t_rep >= 2.0 and ok:
        return "REPRODUCED"
    if t_rep >= 1.0:
        return "PARTIAL"
    return "NOT_REPRODUCED"
