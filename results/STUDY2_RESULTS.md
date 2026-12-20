# Study 2 results — holdout 2013-01..2022-12, one read (unlock 5caa4a7dc7)

SPA p (9 primary combos vs cash) = 0.1524

| id | hold_months | hold_sr | hold_mean_pct | p_mid | holm | dsr | H1 | H2 | verdict |
|---|---|---|---|---|---|---|---|---|---|
| ALL-EW | 120 | 0.29 | 0.117 | 0.2554 | False | 0.364 | False | False | NO |
| ALL-IV | 120 | 0.34 | 0.133 | 0.1964 | False | 0.423 | False | False | NO |
| ALL-STACK | 120 | 0.47 | 0.185 | 0.1244 | False | 0.581 | False | False | NO |
| XS-EW | 120 | 0.02 | 0.01 | 0.4928 | False | 0.112 | False | False | NO |
| XS-IV | 120 | 0.04 | 0.024 | 0.4673 | False | 0.127 | False | False | NO |
| XS-STACK | 120 | 0.12 | 0.071 | 0.4038 | False | 0.18 | False | False | NO |
| TIMING-EW | 120 | 0.49 | 0.353 | 0.0545 | False | 0.603 | False | False | NO |
| TIMING-IV | 120 | 0.47 | 0.307 | 0.0625 | False | 0.578 | False | False | NO |
| TIMING-STACK | 120 | 0.53 | 0.347 | 0.0525 | False | 0.655 | False | False | NO |

## Search arm (the snooping measurement)
Best of 196,605 subset x method combinations on the fit window: SEARCH-STACK of SIZE,VALUE,MOM,LTREV,PROF,ACCR,NSI,IVOL,SMA10,HALLOWEEN
fit Sharpe 1.09, fit-window DSR with N=196,605: 0.996; holdout Sharpe 0.63, mean 0.243%/mo, p 0.042, H1 False, H2 False

## Diversification arithmetic (fit window)
mean component Sharpe 0.31, mean pairwise corr 0.029, predicted 16-way Sharpe 1.04; ALL-EW fit Sharpe 0.88

## Study-1 holdout confirmation (annualized net Sharpe, 2013-2022)

| id | SIZE | VALUE | MOM | STREV | LTREV | PROF | ASSETG | ACCR | NSI | IVOL | EP | SMA10 | HALLOWEEN | TSMOM | TOM | MONDAY |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hold_sr | -0.26 | -0.15 | 0.12 | -0.28 | -0.04 | 0.42 | 0.26 | -0.11 | 0.42 | 0.21 | -0.13 | 0.86 | 0.52 | 0.33 | -0.04 | 0.26 |

## Verdict (written after the single holdout read; the tables above are the record)
**No: the study-1 losers did not combine into a winner.** 0 of 9 pre-registered combinations passed. None
cleared the no-skill null at every block (H1), none beat the free factors (H2), Holm rejected none, SPA
over the 9 gave p = 0.152, and the best DSR was 0.66 (threshold 0.95).
- Diversification works on paper: 16 low-correlated streams (mean pairwise ρ 0.03) took ALL-EW's
  fit-window Sharpe to 0.88, close to the 1.04 the textbook formula predicts. On the holdout it fell to 0.29,
  because the components' own means had decayed. Combining cuts variance; it cannot restore a mean that is gone.
- Timing combinations had the best holdout Sharpe (≈0.5) but failed H2: 2013-2022 was a strong bull market
  and the free market factor explains them.
- **Snooping arm:** the best of 196,605 subset×method combinations had a fit-window Sharpe of 1.09 and a
  fit-window Deflated Sharpe of 0.996 even at N = 196,605. In other words it looked like a deflation-proof
  winner in sample. On the holdout it made Sharpe 0.63 and failed both H1 and H2. A fit-window deflation
  does not protect against regime decay; only the sealed holdout caught it.
- Study-1 holdout confirmation: SIZE, VALUE, STREV, EP and ACCR were negative in 2013-2022; SMA10 (0.86)
  and HALLOWEEN (0.52) were the strongest, consistent with a bull market rather than skill (study-1 T2).
