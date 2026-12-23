# Published, Decayed, and Not Rescued: A Pre-Registered Test of Sixteen Classic Trading Strategies and of Combining the Failures

**Parker Levin**, University of Miami
Working paper, version 1, 2026-12-22. Not peer reviewed. Research only, not investment advice.

## Abstract

We pre-registered a test of 16 well-known trading strategies: eleven cross-sectional stock anomalies and five
market-timing or calendar rules. The registration was committed to version control before any market data
was downloaded. Each strategy was rebuilt from the Ken French Data Library and judged on the period after
its original paper's sample through 2012. It was charged trading costs and had to clear a block-bootstrap
no-skill null, beat free factor baselines and survive Holm and Deflated-Sharpe corrections for the number of
strategies tested. Zero of sixteen passed. Momentum reproduced its published in-sample result; size and
value reproduced partly; out-of-sample returns were 23-50% below in-sample for the three whose published
figures we could confirm. For the other thirteen we could not confirm the published figure before the run, so
those results are exploratory, not true replications. A second pre-registered study asked whether the failures, combined by equal
weights, inverse volatility or diagonal mean-variance stacking, produce a winner on a sealed 2013-2022
holdout read once. None of nine pre-specified combinations did (Hansen SPA p = 0.152). An unconstrained
search over all 196,605 subset-method combinations found one with an in-sample Sharpe ratio of 1.09 that
survived a Deflated Sharpe correction for all 196,605 trials (DSR 0.996). On the holdout its Sharpe fell to
0.63 and it failed both the no-skill null and the factor baseline. Diversifying across decayed anomalies
lowers variance but does not restore the mean, and an in-sample multiple-testing correction did not detect
the decay that the holdout exposed. A separately registered extension tested currency momentum on Federal
Reserve exchange rates, and it also failed out of sample. Three further registered tests, on SPY and QQQ,
were not run because the data costs money.

## 1. Introduction

Hundreds of return predictors have been published (Harvey, Liu & Zhu 2016). Replication studies find that
many do not survive stricter tests (Hou, Xue & Zhang 2020) and that those which do lose much of their return
after publication (McLean & Pontiff 2016: 26% lower out of sample, 58% lower after publication). Chen and
Zimmermann (2022) show that most predictors reproduce when rebuilt carefully, and Jensen, Kelly and
Pedersen (2023) argue that most factors replicate once tested as a group. These papers are about whether
published in-sample results hold up. They do not address the question a practitioner asks next: if each
strategy fails on its own, can a combination of the failures still work?

This paper makes three contributions.
1. **Registration before data.** The metric, tolerance, battery, cost model, correction and holdout were
   committed before any market data existed on disk, and every later step is a timestamped commit
   (Appendix A). The only change after registration (Addendum 1) was made after inspecting file start dates
   and column headers, before any return was computed.
2. **One battery for every kind of strategy.** Cross-sectional anomalies and retail-style calendar and
   trend rules face the same tests, adapted from a model-evaluation battery (model-wringer): a no-skill null,
   free one-line baselines, costs, and date-block bootstrap intervals at several block lengths.
3. **Combining the failures.** We test it under its own registration, correcting for every combination,
   and add a measured snooping arm that shows how good a searched combination can look and what remains
   of it out of sample.

## 2. Pre-registration and design

Study 1 was registered at commit `bcf3702` (Appendix A), before any data download. The batch runner refuses
to run if any registration file differs from its committed version. Study 2 was registered at `5caa4a7`
after study 1's results were committed (`ad74374`) and before the holdout was read. The holdout loader
refuses unless a file names a commit that adds the study-2 registration; that unlock was committed at
`1c30acf`, and the holdout was read in one run.

**Periods.** For each strategy:
- **In-sample (IS)** is the original paper's sample, clipped to the first row of the French file. It is used
  only for the reproduction check.
- **Study-1 out-of-sample (OOS)** runs from the month after the paper's sample to 2012-12. It is split into
  post-sample and post-publication segments for decay.
- **The sealed holdout** is 2013-01 to 2022-12. No data after 2022 was written to disk: the later period is
  reserved for a separate study.
- Strategies with fewer than 60 OOS months are labelled UNDERPOWERED.

**Reproduction tolerance.** A strategy REPRODUCES if its IS t-statistic is at least 2 and at least half the
published t-statistic, or, where only a mean was published, at least half the published mean. It is PARTIAL
if t ≥ 1, and NOT_REPRODUCED otherwise. It is UNVERIFIABLE if no figure could be confirmed from the primary
source before the run. The tolerance is wide on purpose (Section 3).

## 3. Data and costs

**Data.** Ken French Data Library: value-weighted monthly decile or quintile portfolio returns, the
Fama-French factors, the momentum and short-term reversal factors, and the daily market factor. Sixteen
files were downloaded on 2026-12-20; the SHA-256 of each zip and of each holdout file is in
`data/MANIFEST.json`. The library is published for research use. This paper cites it and ships a fetch
script and hashes, not the data files.

Known problems, stated in the registration:
- **Revisions and look-ahead.** French rebuilds every file each year from current CRSP and Compustat data,
  so the in-sample history is not what the original authors saw. Pre-1963 accounting data is back-filled.
- **Construction mismatch.** The papers often use equal weights, NYSE-only samples or other formation
  windows; French uses value weights and NYSE breakpoints. Each mismatch is recorded in `rep/published.csv`.
- **Survivorship** is small for CRSP-based files, which keep delisted firms. We avoided single-ticker
  sources such as yfinance for that reason.

**Costs.** Long-short spreads pay 2 legs × monthly one-way turnover × 25 bps (stress case 50 bps). Turnover
tiers follow Novy-Marx and Velikov (2016): low 10% a month (size, value, E/P, profitability, investment,
accruals, issuance, long-term reversal), mid 35% (momentum, idiosyncratic volatility), high 100% (short-term
reversal). Timing rules pay 10 bps per unit of position change (stress case 25 bps); cash earns the T-bill
rate. These are approximations, not measured costs.

## 4. Strategies

| Id | Paper | Registered IS | Construction on French data |
|---|---|---|---|
| SIZE | Banz (1981) | 1936-1975 | smallest − largest size decile |
| VALUE | Fama & French (1992) | 1963:07-1990 | high − low B/M decile |
| MOM | Jegadeesh & Titman (1993) | 1965-1989 | high − low 12-2 prior-return decile |
| STREV | Jegadeesh (1990) | 1934-1987 | low − high prior-month decile |
| LTREV | De Bondt & Thaler (1985) | 1926:07-1982 | low − high 60-13 prior-return decile |
| PROF | Novy-Marx (2013) | 1963:07-2010 | high − low operating profitability (proxy for gross) |
| ASSETG | Cooper, Gulen & Schill (2008) | 1968:07-2003 | low − high investment decile |
| ACCR | Sloan (1996) | 1963:07-1991 | low − high accruals decile |
| NSI | Pontiff & Woodgate (2008) | 1970-2003 | low − high positive-issuance decile |
| IVOL | Ang, Hodrick, Xing & Zhang (2006) | 1963:07-2000 | low − high residual-variance decile |
| EP | Basu (1977) | 1957:04-1971:03 | high − low E/P decile |
| SMA10 | Faber (2007) | 1973-2005 | market when above its 10-month average, else bills |
| HALLOWEEN | Bouman & Jacobsen (2002) | 1970-1998:08 | market November-April, bills May-October |
| TSMOM | Moskowitz, Ooi & Pedersen (2012) | 1985-2009 | long/short market on sign of 12-month excess return |
| TOM | Ariel (1987); Lakonishok & Smidt (1988) | 1963-1981 | market on the last day and first three days of each month |
| MONDAY | French (1980) | 1953-1977 | market except Mondays |

A seventeenth strategy, low beta (Black, Jensen & Scholes 1972; Frazzini & Pedersen 2014), was registered
and then dropped by Addendum 1 before any run: French's beta portfolios begin in 1963-07, leaving no usable
in-sample months for trailing betas.

## 5. The battery

All tests are on the study-1 OOS window, net of base costs.
- **T1, no-skill null.** Circular block bootstrap of the centred series. The one-sided lower 95% bound of the
  mean must be positive at block lengths 3, 6 and 12 months (5, 21 and 63 days for daily rules). Timing
  rules must also beat a circular-shift null, in which the position is shifted against returns at every lag,
  keeping its exposure and persistence but destroying its timing.
- **T2, free baselines.** Long-short: the alpha on market, momentum and short-term reversal (dropping the
  strategy's own factor) must have a positive lower bound at every block. Timing: the paired Sharpe
  difference against buy-and-hold must have a positive lower bound at every block.
- **T3, multiple testing.** Holm-Bonferroni across the batch at α = 0.05, plus a Deflated Sharpe Ratio
  (Bailey & López de Prado 2014) ≥ 0.95 with N = all strategies evaluated.
- **PASS** requires reproduction (or partial), at least 60 OOS months, T1, T2, Holm and DSR.

**Known-answer validation** on synthetic data, before registration:
- pure-noise series pass T1 no more often than the nominal 5% allows (at most 8 of 60 runs) and
  never survive Holm as a batch;
- a planted Sharpe-1 stream passes T1 and T2;
- a static exposure fails the shift null while true regime timing passes it;
- SPA detects a planted edge but not noise;
- dry runs on fake data produced no false PASS.

## 6. Study 1 results

**Reproduction.**
- MOM reproduced: IS t = 5.13 against a published 3.07. French's 12-2 value-weighted spread earned 1.64% a
  month against Jegadeesh and Titman's 0.95% for 6-6.
- SIZE (t = 1.84) and VALUE (t = 2.33) reproduced partly, as expected given value weighting and, for size, a
  published slope rather than a spread.
- For the other 13 no published figure could be confirmed from the paper itself before the run (most are
  paywalled). Their results are exploratory, not replication claims.

**Out of sample.** Zero of sixteen passed (Table 2). Fourteen FAIL; PROF (24 months) and TSMOM (36) are
UNDERPOWERED.

Table 2. Study 1, OOS (paper sample end → 2012-12), net of base costs. Sharpe annualised. The T1 column is
the bootstrap part only. The circular-shift p-values for the timing rules are SMA10 0.016, HALLOWEEN 0.094,
TSMOM 0.769, TOM 0.005 and MONDAY 0.007, so HALLOWEEN and TSMOM also miss the shift null.

| Id | Repro | IS t | OOS months | OOS Sharpe | Stress Sharpe | OOS/IS mean | p (6) | DSR | T1 | T2 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SIZE | PARTIAL | 1.84 | 444 | 0.19 | 0.16 | 0.50 | 0.151 | 0.04 | ✗ | ✗ | FAIL |
| VALUE | PARTIAL | 2.33 | 264 | 0.28 | 0.24 | 0.77 | 0.141 | 0.18 | ✗ | ✗ | FAIL |
| MOM | REPRODUCED | 5.13 | 276 | 0.36 | 0.28 | 0.64 | 0.047 | 0.30 | ✗ | ✓ | FAIL |
| STREV | unverif. | 6.36 | 300 | −0.26 | −0.54 | 0.02 | 0.940 | 0.00 | ✗ | ✗ | FAIL |
| LTREV | unverif. | 2.94 | 360 | 0.09 | 0.06 | 0.22 | 0.333 | 0.02 | ✗ | ✗ | FAIL |
| PROF | unverif. | 1.18 | 24 | 0.59 | 0.53 | 2.64 | 0.294 | 0.56 | ✗ | ✗ | UNDERPOWERED |
| ASSETG | unverif. | 4.15 | 108 | −0.17 | −0.24 | −0.12 | 0.683 | 0.03 | ✗ | ✗ | FAIL |
| ACCR | unverif. | 2.56 | 252 | 0.37 | 0.31 | 1.01 | 0.037 | 0.31 | ✓ | ✗ | FAIL |
| NSI | unverif. | 3.36 | 108 | 0.43 | 0.37 | 0.77 | 0.119 | 0.45 | ✗ | ✗ | FAIL |
| IVOL | unverif. | 2.35 | 144 | 0.11 | 0.04 | 0.61 | 0.350 | 0.10 | ✗ | ✗ | FAIL |
| EP | unverif. | 1.67 | 501 | 0.36 | 0.32 | 1.17 | 0.015 | 0.22 | ✓ | ✓ | FAIL |
| SMA10 | unverif. | 2.33 | 84 | 0.61 | 0.59 | 1.18 | 0.088 | 0.63 | ✗ | ✗ | FAIL |
| HALLOWEEN | unverif. | 3.15 | 172 | 0.45 | 0.42 | 0.83 | 0.042 | 0.47 | ✓ | ✗ | FAIL |
| TSMOM | unverif. | 2.71 | 36 | 0.56 | 0.55 | 1.07 | 0.145 | 0.56 | ✗ | ✗ | UNDERPOWERED |
| TOM | unverif. | 3.65 | 372 | 0.40 | −0.08 | 1.17 | 0.011 | 0.34 | ✓ | ✗ | FAIL |
| MONDAY | unverif. | 7.00 | 420 | −0.04 | −1.00 | 0.65 | 0.608 | 0.00 | ✗ | ✗ | FAIL |

**Closest calls.**
- **EP** cleared T1 and T2 but not Holm (p = 0.015 against a first Holm threshold of 0.05/16) or the DSR.
- **TOM** had the lowest p (0.011) but did not beat buy-and-hold, and its Sharpe turns negative at stress
  costs.
- **MOM** beat the free baselines (alpha 1.2% a month) but its confidence interval crossed zero at one block
  length, which reflects momentum crash risk.

**Decay.** Among the three strategies with a confirmed published figure, OOS gross means were 50% (SIZE),
77% (VALUE) and 64% (MOM) of in-sample, a 23-50% drop. That brackets McLean and Pontiff's 26% post-sample
figure and is below their 58% post-publication figure. Short-term reversal kept 2% of its in-sample mean,
and asset growth turned negative.

A caveat on the timing rules: their IS t-statistic tests the strategy's own excess return, which contains
the equity premium. It is not a test of the calendar effect itself. Their verdicts rest on T2 and the shift
null, which the registration made binding.

## 7. Study 2: combining the failures

**Pool.** All 16 strategies, a pool fixed by the study-1 rule: no strategy passed and none was
NOT_REPRODUCED.

**Design.**
- **Fit window** 1964-2012, the span where all 16 exist.
- **Primary family** of 9 = {all 16, 11 cross-sectional, 5 timing} × {equal weight, inverse volatility,
  diagonal mean-variance "stack" with w ∝ max(0, μ/σ²)}. Weights are fixed on the fit window, plus a 5 bp
  monthly rebalancing charge.
- **A WINNER needs:**
  - T1 and T2 on the holdout;
  - Holm across the 9;
  - Hansen's (2005) SPA p < 0.05 across the 9 against cash;
  - DSR ≥ 0.95 with N = 25 (16 strategies + 9 combinations).
- **Snooping arm.** All 2¹⁶ − 1 subsets × 3 methods = 196,605 combinations, ranked on the fit window. The
  best is reported with a fit-window DSR at N = 196,605 and its holdout result. It was registered as a
  measurement, never a candidate.

**Results.** Zero of nine primary combinations is a WINNER (Table 3). SPA p = 0.152; the best DSR is 0.66.

Table 3. Study 2, sealed holdout 2013-01 to 2022-12 (120 months), read once.

| Combination | Holdout Sharpe | Mean %/mo | p (6) | DSR | T1 | T2 | Verdict |
|---|---|---|---|---|---|---|---|
| ALL-EW | 0.29 | 0.117 | 0.255 | 0.36 | ✗ | ✗ | NO |
| ALL-IV | 0.34 | 0.133 | 0.196 | 0.42 | ✗ | ✗ | NO |
| ALL-STACK | 0.47 | 0.185 | 0.124 | 0.58 | ✗ | ✗ | NO |
| XS-EW | 0.02 | 0.010 | 0.493 | 0.11 | ✗ | ✗ | NO |
| XS-IV | 0.04 | 0.024 | 0.467 | 0.13 | ✗ | ✗ | NO |
| XS-STACK | 0.12 | 0.071 | 0.404 | 0.18 | ✗ | ✗ | NO |
| TIMING-EW | 0.49 | 0.353 | 0.055 | 0.60 | ✗ | ✗ | NO |
| TIMING-IV | 0.47 | 0.307 | 0.063 | 0.58 | ✗ | ✗ | NO |
| TIMING-STACK | 0.53 | 0.347 | 0.053 | 0.66 | ✗ | ✗ | NO |

**Why diversification did not rescue the pool.** The 16 streams are nearly uncorrelated (mean pairwise
correlation 0.03 on the fit window). The textbook formula SR_p = SR̄·√(N/(1+(N−1)ρ̄)) predicts a combined
Sharpe of 1.04, and the equal-weight portfolio's fit-window Sharpe was 0.88, so diversification worked as
advertised in sample. On the holdout the same portfolio made 0.29. Combining reduces variance; it cannot
restore component means that have decayed. Timing combinations did best on the holdout (≈0.5), but
2013-2022 was a strong bull market and the market factor explains them (T2).

**The snooping arm.** The best of 196,605 combinations used ten strategies (SIZE, VALUE, MOM, LTREV, PROF,
ACCR, NSI, IVOL, SMA10, HALLOWEEN) with stacking weights. Its fit-window Sharpe was 1.09, and its
fit-window Deflated Sharpe at N = 196,605 was 0.996: a researcher who searched, then deflated honestly for
the full search, would have called it a discovery. On the holdout it made a Sharpe of 0.63 and failed both
T1 and T2. The deflation correctly prices selection among trials drawn from one distribution; it does not
price the shift between the fit window, which contains every strategy's own in-sample period, and the years
after. Only the sealed holdout caught this.

**Study-1 holdout confirmation** (net Sharpe 2013-2022):
- negative for SIZE (−0.26), VALUE (−0.15), STREV (−0.28), LTREV (−0.04), ACCR (−0.11), EP (−0.13) and
  TOM (−0.04);
- strongest for SMA10 (0.86) and HALLOWEEN (0.52), both mostly long the market in a rising decade.

## 8. Limits

1. **Thirteen of sixteen reproductions are unverifiable.** We could confirm published figures from the
   papers for only three strategies before the run. The rest are exploratory. The registration froze the
   published-figures file at the study-1 run, so figures found later could be shown for context but could
   not change these labels.
2. **Value-weighted French portfolios** are not the papers' constructions. The results speak to these
   anomalies as an investor could hold them from public data, not to the original tables.
3. **Approximate costs.** Turnover tiers are class averages, not measured turnover, which could err in
   either direction. Borrowing costs and short-sale constraints are ignored, which favours the strategies.
4. **One market, one period.** US equities only, and a holdout dominated by one bull decade. A NO here does
   not mean these ideas never work; it means they did not earn a reliable premium over free factors in this
   test.
5. **The holdout is spent.** Any further test of these hypotheses needs new data.
6. **Small batch.** Sixteen strategies is far fewer than the 200+ in Chen and Zimmermann. The
   registered extension (Appendix C) was meant to add four strategies on other data. Only one was run; the
   other three were **not run because of data cost**, so this paper says nothing about whether they work.
7. **The registration was private.** It was committed to a local repository and not lodged with a registry or
   published until the study was finished. Commit dates are set by the author's computer, so a reader can see
   the order of the steps but cannot independently verify when they happened.

## 9. Conclusion

Under a registration committed before any data was loaded, sixteen classic strategies did not survive the
period after their papers once costs, a no-skill null, free baselines and multiple-testing corrections
were applied. Combining the failures did not produce a winner either. The most useful finding for
practitioners is the snooping arm: a combination that passes a Deflated Sharpe correction for every trial
in the search can still fail out of sample. A sealed, single-read holdout is what made the difference.

## References

- Ang, A., Hodrick, R., Xing, Y., Zhang, X. (2006). The cross-section of volatility and expected returns. *Journal of Finance* 61, 259-299.
- Ariel, R. (1987). A monthly effect in stock returns. *Journal of Financial Economics* 18, 161-174.
- Bailey, D., López de Prado, M. (2014). The deflated Sharpe ratio. *Journal of Portfolio Management* 40(5), 94-107.
- Banz, R. (1981). The relationship between return and market value of common stocks. *Journal of Financial Economics* 9, 3-18.
- Basu, S. (1977). Investment performance of common stocks in relation to their price-earnings ratios. *Journal of Finance* 32, 663-682.
- Black, F., Jensen, M., Scholes, M. (1972). The capital asset pricing model: some empirical tests. In Jensen, M. (ed.), *Studies in the Theory of Capital Markets*, 79-121. New York: Praeger.
- Bouman, S., Jacobsen, B. (2002). The Halloween indicator. *American Economic Review* 92, 1618-1635.
- Chen, A., Zimmermann, T. (2022). Open source cross-sectional asset pricing. *Critical Finance Review* 11, 207-264.
- Cliff, M., Cooper, M., Gulen, H. (2008). Return differences between trading and non-trading hours: like night and day. Working paper, SSRN 1004081.
- Cooper, M., Gulen, H., Schill, M. (2008). Asset growth and the cross-section of stock returns. *Journal of Finance* 63, 1609-1651.
- De Bondt, W., Thaler, R. (1985). Does the stock market overreact? *Journal of Finance* 40, 793-805.
- Faber, M. (2007). A quantitative approach to tactical asset allocation. *Journal of Wealth Management* 9(4), 69-79.
- Fama, E., French, K. (1992). The cross-section of expected stock returns. *Journal of Finance* 47, 427-465.
- Frazzini, A., Pedersen, L. (2014). Betting against beta. *Journal of Financial Economics* 111, 1-25.
- French, K. (1980). Stock returns and the weekend effect. *Journal of Financial Economics* 8, 55-69.
- Hansen, P. (2005). A test for superior predictive ability. *Journal of Business & Economic Statistics* 23, 365-380.
- Gao, L., Han, Y., Li, S. Z., Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129, 394-414.
- Harvey, C., Liu, Y., Zhu, H. (2016). … and the cross-section of expected returns. *Review of Financial Studies* 29, 5-68.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics* 6, 65-70.
- Hou, K., Xue, C., Zhang, L. (2020). Replicating anomalies. *Review of Financial Studies* 33, 2019-2133.
- Jegadeesh, N. (1990). Evidence of predictable behavior of security returns. *Journal of Finance* 45, 881-898.
- Jegadeesh, N., Titman, S. (1993). Returns to buying winners and selling losers. *Journal of Finance* 48, 65-91.
- Jensen, T., Kelly, B., Pedersen, L. (2023). Is there a replication crisis in finance? *Journal of Finance* 78, 2465-2518.
- Lakonishok, J., Smidt, S. (1988). Are seasonal anomalies real? A ninety-year perspective. *Review of Financial Studies* 1, 403-425.
- McLean, R. D., Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance* 71, 5-32.
- Menkhoff, L., Sarno, L., Schmeling, M., Schrimpf, A. (2012). Currency momentum strategies. *Journal of Financial Economics* 106, 660-684.
- Moskowitz, T., Ooi, Y. H., Pedersen, L. (2012). Time series momentum. *Journal of Financial Economics* 104, 228-250.
- Novy-Marx, R. (2013). The other side of value: the gross profitability premium. *Journal of Financial Economics* 108, 1-28.
- Novy-Marx, R., Velikov, M. (2016). A taxonomy of anomalies and their trading costs. *Review of Financial Studies* 29, 104-147.
- Pontiff, J., Woodgate, A. (2008). Share issuance and cross-sectional returns. *Journal of Finance* 63, 921-945.
- Sloan, R. (1996). Do stock prices fully reflect information in accruals and cash flows about future earnings? *The Accounting Review* 71, 289-315.

Journal, volume, pages and year were checked against Crossref on 2026-12-22 for every entry except Black,
Jensen and Scholes (1972), Cliff, Cooper and Gulen (2008) and Holm (1979), which are not indexed there under
these titles. Those three were checked against other listings: the EconBiz library catalogue (chapter, pages
79-121), a journal reference list that gives SSRN 1004081, and Holm's JSTOR record (4615733).

**Tools.** The code, the analysis and the text were produced with an AI coding assistant (Claude) under the
author's direction.

## Appendix A. Reproducibility: commit trail

Each step is one commit in this repository, in this order. The public history is a cleaned copy of the private
one: `PUBLIC_COPY_NOTES.md` lists what was masked and maps every original commit to its public one.

| Commit | Step |
|---|---|
| `bcf3702` | Study 1 registration (prereg, strategies, battery, runner, published figures); no data on disk |
| `8a604a8` | Batch-2 candidate list (no registered file changed) |
| `32bda81` | Addendum 1 (LOWBETA dropped) + data manifest (SHA-256 per file); no returns computed |
| `ad74374` | Study 1 results (runner verified registration at `32bda81`) |
| `5caa4a7` | Study 2 registration (prereg, code, tests) |
| `1c30acf` | Holdout unlock naming `5caa4a7` |
| `b463e77` | Study 2 verdict (single holdout read) |
| `dcfe5ce` | Batch-2 registration (currency momentum, intraday momentum, overnight returns) |
| `0feae3d` | Batch-3 registration (IBS on QQQ) |
| `e51efab` | Data-source addenda, currency-momentum runner and tests; no returns computed |
| `450ce75` | Currency-momentum verdict |
| `29b6215` | Three paid-data tests recorded as not run |

To reproduce, from the repository root:
1. `python -c "from rep.data import fetch_and_split; fetch_and_split()"`. French files are revised yearly,
   so compare against `data/MANIFEST.json`. A different hash means a revised file, not an error.
2. `python -m rep.run_batch1`
3. `python -m rep.study2`

4. `python -m rep.fed_h10`, then `python -m rep.run_fxmom` (Appendix C)

Tests: `python -m pytest tests` (19 tests, synthetic data only). `python tools/check_paper.py` compares
Tables 2-4 with the result files.

## Appendix B. Published figures used for reproduction

See `PUBLISHED_FIGURES_v1.md`. Confirmed from primary sources: Banz (1981) Table 1, Fama-French (1992)
Tables III-IV, Jegadeesh-Titman (1993) Table I, McLean-Pontiff (2016) abstract. Two of these copies are
third-party scans, to be checked against the DOI.

## Appendix C. Registered extension: one test run, three not run

Four more strategies were registered after study 2. They are separate Holm families, they never enter the
study-2 combinations, and they cannot change any verdict above.

Table 4. Status of the registered extension.

| Strategy | Paper | Status |
|---|---|---|
| Currency momentum | Menkhoff, Sarno, Schmeling & Schrimpf (2012) | Run: FAIL |
| Intraday momentum, SPY | Gao et al. (2018) | **Not run: data cost** |
| Overnight returns, SPY | Cliff, Cooper & Gulen (2008) | **Not run: data cost** |
| Internal bar strength, QQQ | practitioner rule; no paper confirmed | **Not run: data cost** |

**Currency momentum.** Nine G10 currencies against the dollar, long the three with the highest prior-month
return and short the three with the lowest, on Federal Reserve H.10 noon rates (public domain; source: Board
of Governors of the Federal Reserve System).

| | 1976-01 to 2010-01 | 2011-01 to 2022-12 |
|---|---|---|
| Months | 409 | 144 |
| Mean before costs, %/mo | 0.277 (published 0.788) | -0.007 |
| t before costs | 2.24 (published 5.31) | -0.05 |
| Net Sharpe | not reported | -0.17 (-0.32 at double costs) |

It reproduced partly in sample and failed out of sample (p = 0.72, DSR 0.004). This is a simpler version than
the paper's: 9 currencies instead of 48, spot returns without interest differentials, and assumed costs of
3 bps per unit traded.

**The three tests not run.** Rules, windows and corrections were registered, but no return was computed and
no data was loaded for any of them. A free source we considered (Dukascopy) allows only personal,
non-commercial use and bars automated download without written consent. The licensed source we chose permits
published research but charges for each ticker, and we decided not to buy it. That decision came after the
currency result was known. The currency test keeps its registered Holm threshold of 0.05/3 although two of
the three tests in its family were not run. These are missing results, not failures.
