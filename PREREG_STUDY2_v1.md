# Pre-registration — Study 2: do study-1 losers combine into a winner?

Registered 2026-12-20, after study 1's results (commit ad74374) and before any read of the sealed holdout.
The commit adding this file is the registration and is the hash written to `HOLDOUT_UNLOCK`; `rep/study2.py`
refuses to run if it, `rep/strategies.py`, `rep/battery.py` or `rep/data.py` differ from that commit.
Code is in `rep/study2.py`; known-answer tests in `tests/test_study2.py` (SPA finds a planted edge and
not noise; weights sum to one; the search counts every subset). Smoke-run on fake data only.

## 1. Pool (fixed by study 1, rule §7)
All 16 tested strategies: SIZE, VALUE, MOM, STREV, LTREV, PROF, ASSETG, ACCR, NSI, IVOL, EP, SMA10,
HALLOWEEN, TSMOM, TOM, MONDAY. None passed; 13 are flagged UNVERIFIABLE (no confirmed published figure).
Inputs are each strategy's monthly net-of-base-cost excess return, built exactly as in study 1 (daily rules
compounded to months).

## 2. Windows
- Fit window 1964-01 → 2012-12 (588 months, the span where all 16 exist). Weights and the search use only it.
- Holdout 2013-01 → 2022-12 (120 months). Read once, in the single run of `python -m rep.study2`.
  Nothing from 2023 on exists on disk.

## 3. Combinations (the primary family = 9)
Subsets: ALL (16), XS (11 cross-sectional), TIMING (5 timing). Methods:
- EW: equal weights.
- IV: inverse volatility on the fit window (model-wringer `combine.weights` rule).
- STACK: diagonal mean-variance, w_i ∝ max(0, mean_i / var_i) on the fit window, normalised (all zero → EW).
Weights are fixed for the whole holdout (no refit). Costs: components already carry study-1 base costs;
the combination pays a further 5 bps a month for rebalancing.

## 4. The snooping arm (measured, not a candidate)
Every non-empty subset of the 16 × 3 methods = 196,605 combinations, ranked by fit-window Sharpe. The best
one is reported with its fit Sharpe, its fit-window Deflated Sharpe at N = 196,605, and its holdout result.
It cannot be declared a winner: it exists to show how much an unconstrained search finds and how much
survives.

## 5. Tests on the holdout (each primary combination)
- H1 no-skill null: circular block-bootstrap lower 95% bound of the mean > 0 at blocks 3, 6 and 12.
- H2 free baselines: alpha on [Mkt-RF, UMD, ST_Rev], pairs block-bootstrap lower bound > 0 at every block.
- Multiple testing, all required:
  - Holm-Bonferroni over the 9 primary p-values (block 6), family α = 0.05;
  - Hansen (2005) consistent SPA over the 9 against cash, p < 0.05 (White's Reality Check is the
    non-studentised special case; SPA is the stricter-power choice);
  - Deflated Sharpe ≥ 0.95 with N = 25 (16 study-1 strategies + 9 primary combinations), var_SR across the 9.
- **WINNER** = H1 and H2 and Holm and SPA and DSR. Otherwise **NO**.
The study's answer is "yes, losers combined into a winner" only if at least one primary combination is a
WINNER. Reported whatever the answer.

## 6. Also reported (no gate)
- Diversification arithmetic: predicted SR_p = mean SR × sqrt(N / (1 + (N−1)·mean ρ)) on the fit window
  against the realised fit and holdout Sharpe of ALL-EW.
- Study-1 holdout confirmation: each strategy's 2013-2022 net Sharpe (registered in study 1 §3).

Fails if: the holdout is read before this commit, read twice, or a result is reported without the
corrections above.

## Addenda
(none)
