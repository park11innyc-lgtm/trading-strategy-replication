# Pre-registration — Study 1: do published trading strategies survive out of sample after costs?

Registered 2026-12-20, before any market data was downloaded or loaded. The commit that adds this file is
the registration. `rep/strategies.py`, `rep/battery.py` and `rep/published.csv` are part of it; the batch
runner refuses to run if any of them differ from the committed version. Changes after registration go in a
dated addendum below, made before the run they affect, never after seeing a result.

## 1. Question
For each strategy in batch 1 (17, listed in `rep/strategies.py`): (a) does the paper's in-sample effect
reproduce on free public data, and (b) does the strategy earn a positive return after costs out of
sample, beyond a no-skill null and free one-line baselines, after correcting for the number of strategies
tested?

## 2. Data
Ken French Data Library (free, re-downloadable; sha256 of each zip in `data/MANIFEST.json`). Value-weighted
monthly portfolio returns (first table of each file), factor files, daily market factor. Only rows up to
2022-12-31 are ever written to disk (the Markets KISS window, 2023-01 onward, stays unread).
Known risks, stated before running:
- **Look-ahead / revision:** French rebuilds every file from current CRSP/Compustat each year, so the
  "in-sample" history is not the data the authors saw. Back-filled Compustat (pre-1963 book data) inflates
  early value/profitability. This is why the reproduction tolerance is wide.
- **Survivorship:** CRSP includes delisted stocks with delisting returns, so survivorship bias is small for
  these files; it is NOT small for yfinance/Stooq single-ticker data, which is why batch 1 does not use them.
- **Construction mismatch:** papers often use equal weights, NYSE-only samples or other formation windows;
  French uses value weights, NYSE breakpoints and its own windows. Each mismatch is in `rep/published.csv`.
- **Daily data:** French daily market factor starts 1926-07. Calendar rules use it with zero slippage
  beyond the stated cost.

## 3. Periods
- IS = the paper's sample window (clipped to the French file's first row).
- Study-1 OOS = first month after the paper's sample → 2012-12-31. Reported as two parts: post-sample
  (to the publication year) and post-publication (McLean-Pontiff decay).
- Sealed holdout = 2013-01-01 → 2022-12-31. Written to its own folder at fetch time; `load_holdout` refuses
  to read it unless `HOLDOUT_UNLOCK` names a commit that adds `PREREG_STUDY2`. Read once, in one run, giving
  study-1 confirmation rows and study-2 verdicts together.
- A strategy with fewer than 60 OOS months is **UNDERPOWERED** for study 1 (expected: PROF, TSMOM); its
  holdout row is its confirmatory test.

## 4. Reproduction check (outside verifier)
Published figures come from the paper itself (`PUBLISHED_FIGURES_v1.md`), recorded before data load, signed
in the long-minus-short direction. On the IS window, gross:
- Rule A (published t): REPRODUCED if t_rep ≥ 2 and t_rep ≥ 0.5 × t_pub.
- Rule B (only published mean): REPRODUCED if t_rep ≥ 2 and mean_rep ≥ 0.5 × mean_pub.
- PARTIAL if t_rep ≥ 1. NOT_REPRODUCED otherwise. UNVERIFIABLE if no primary-source figure exists.
No out-of-sample claim is made for NOT_REPRODUCED. UNVERIFIABLE strategies are run and shown, labelled
"exploratory, not a replication claim".

## 5. Metric and costs
Primary metric: annualized Sharpe of net excess returns on the study-1 OOS window, set against the IS
Sharpe and the published figure. Costs (approximate classes after Novy-Marx & Velikov 2016):
- Long-short: monthly cost = 2 legs × turnover × c, c = 25 bps one-way (stress 50 bps); turnover per leg
  low 10%, mid 35%, high 100% a month (tier per strategy in `rep/strategies.py`).
- Market timing: c = 10 bps per unit of position change (stress 25 bps). Cash earns the T-bill rate.
Verdicts use the base cost; the stress row is reported.

## 6. Battery (all on study-1 OOS, net of base cost)
- **T1 no-skill null:** circular date-block bootstrap of the centered series; one-sided p for mean > 0 and
  lower 95% bound of the mean, at blocks 3/6/12 months (daily: 5/21/63 days). Pass = lower bound > 0 at
  every block. Timing rules must also beat a circular-shift null (position shifted against returns at every
  lag ≥ 12 months / 63 days, stride 1 / 5): shift p < 0.05.
- **T2 free baselines:** long-short — OLS alpha on [Mkt-RF, UMD, ST_Rev] (the strategy's own factor
  dropped from the set), pairs block bootstrap lower bound > 0 at every block. Timing — paired Sharpe
  difference vs buy-and-hold market on the same dates, lower bound > 0 at every block.
- **T3 multiple testing:** Holm-Bonferroni at family α = 0.05 over the batch's T1 p-values (block 6 / 21);
  plus Deflated Sharpe ≥ 0.95, monthly series, N = every strategy definition ever evaluated in
  `results/TRIALS.jsonl` (≥ 17), var_SR = cross-strategy variance of monthly OOS Sharpes.
- **T4 decay (reported, no gate):** OOS mean / IS mean; post-publication mean / IS mean; compared with
  McLean-Pontiff's 26% / 58%.

## 7. Verdicts
- **PASS:** REPRODUCED or PARTIAL, ≥ 60 OOS months, T1 and T2 at every block, Holm reject, DSR ≥ 0.95.
- **ATTRIBUTED:** T1 and Holm pass, T2 fails (a free factor explains it).
- **FAIL:** anything else with ≥ 60 OOS months.
- **UNDERPOWERED / NOT_REPRODUCED / UNVERIFIABLE** as defined above.
Study 2's pool = every strategy whose reproduction is REPRODUCED, PARTIAL or UNVERIFIABLE and whose verdict
is not PASS (UNVERIFIABLE members flagged). Fixed by study 1's committed results, before the holdout opens.

## 8. Study 2 (committed separately, later)
Registered after batch-1 results are committed and before the holdout is read: equal-weight, inverse-vol
(model-wringer `combine.equal_risk`) and a simple stacking rule, weights fit on study-1 data only; every
combination counted, corrected with Hansen SPA / White Reality Check over the full set and DSR with N = all
combinations; one holdout read. Reported whatever the answer.

## 9. Known-answer checks before the real run
`tests/test_battery.py`: pure-noise streams must not PASS T1 at 5% more than ~5% of the time and never
survive Holm as a batch; a planted edge (Sharpe 1.0, 240 months) must pass T1 and T2; the holdout loader must
refuse without an unlock; the runner must refuse a dirty registration.

## Addenda
**Addendum 1 (2026-12-20, after data fetch, before any return was computed).** Only file start dates and
column headers were inspected. `Portfolios_Formed_on_BETA` starts 1963-07, so LOWBETA's registered IS window
(1931-1965) leaves under 30 months, too few for the trailing 36-60 month betas. LOWBETA is dropped from batch 1
as UNTESTABLE (candidate for batch 2 with stock-level data). Batch 1 = 16 strategies; Holm family = 16.
Also noted: NI deciles exclude negative issuers (`< 0`, `ZERO` columns), so NSI = lowest positive-issuance
decile minus highest; AC/INV/OP/NI/RESVAR start 1963-07, so ACCR's IS window is 1963-07..1991-12 as registered.
Data: `data/MANIFEST.json` (sha256 of each zip and of each holdout file), fetched 2026-12-20 with
`rep.data.fetch_and_split` (Python urllib), source files run to 2026-10; nothing after 2022-12-31 written.
