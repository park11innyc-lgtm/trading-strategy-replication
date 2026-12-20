"""Known-answer checks for study-2 machinery (synthetic data only)."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rep import study2 as S2


def test_spa_noise_and_edge():
    rng = np.random.default_rng(0)
    noise = rng.normal(0, 0.03, (120, 9))
    assert S2.spa(noise, n=500) > 0.05
    edge = noise.copy()
    edge[:, 2] += 0.012                         # one combo, planted t ~ +4.4 on top of its noise
    assert S2.spa(edge, n=500) < 0.05


def test_weights():
    F = pd.DataFrame({"a": [0.01, 0.03, -0.01, 0.02], "b": [0.02, -0.02, 0.04, -0.03]})
    for m in S2.METHODS:
        w = S2.weights(F, m)
        assert abs(w.sum() - 1) < 1e-12 and (w >= 0).all()
    assert np.allclose(S2.weights(F, "EW"), [0.5, 0.5])
    assert S2.weights(F, "IV")[0] > 0.5         # a is less volatile


def test_search_counts_every_combo_and_finds_planted():
    rng = np.random.default_rng(1)
    F = pd.DataFrame(rng.normal(0, 0.04, (300, 5)), columns=list("abcde"))
    F["c"] += 0.02
    n, best, sr, var = S2.subset_search(F)
    assert n == 3 * (2 ** 5 - 1)
    assert "c" in best[1]
