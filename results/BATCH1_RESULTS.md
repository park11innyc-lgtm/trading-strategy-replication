# Batch 1 results (registration commit 32bda81a74, N trials = 16)

| id | reproduction | t_rep_is | is_sr | oos_months | oos_sr_net | oos_sr_stress | decay_oos | decay_postpub | alpha_m_pct | shift_p | p_mid | holm | dsr | T1 | T2 | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SIZE | PARTIAL | 1.84 | 0.27 | 444 | 0.19 | 0.16 | 0.5 | 0.08 | 0.095 |  | 0.1514 | False | 0.041 | False | False | FAIL |
| VALUE | PARTIAL | 2.33 | 0.41 | 264 | 0.28 | 0.24 | 0.77 | 0.73 | 0.429 |  | 0.1414 | False | 0.176 | False | False | FAIL |
| MOM | REPRODUCED | 5.13 | 0.92 | 276 | 0.36 | 0.28 | 0.64 | 0.49 | 1.205 |  | 0.047 | False | 0.297 | False | True | FAIL |
| STREV | UNVERIFIABLE | 6.36 | 0.5 | 300 | -0.26 | -0.54 | 0.02 | 0.07 | -0.539 |  | 0.94 | False | 0.0 | False | False | FAIL |
| LTREV | UNVERIFIABLE | 2.94 | 0.38 | 360 | 0.09 | 0.06 | 0.22 | 0.33 | 0.219 |  | 0.3333 | False | 0.017 | False | False | FAIL |
| PROF | UNVERIFIABLE | 1.18 | 0.13 | 24 | 0.59 | 0.53 | 2.64 |  | 0.884 |  | 0.2944 | False | 0.562 | False | False | UNDERPOWERED |
| ASSETG | UNVERIFIABLE | 4.15 | 0.64 | 108 | -0.17 | -0.24 | -0.12 | 0.24 | -0.121 |  | 0.6827 | False | 0.027 | False | False | FAIL |
| ACCR | UNVERIFIABLE | 2.56 | 0.41 | 252 | 0.37 | 0.31 | 1.01 | 0.78 | 0.316 |  | 0.0365 | False | 0.308 | True | False | FAIL |
| NSI | UNVERIFIABLE | 3.36 | 0.52 | 108 | 0.43 | 0.37 | 0.77 | 1.29 | 0.461 |  | 0.1194 | False | 0.447 | False | False | FAIL |
| IVOL | UNVERIFIABLE | 2.35 | 0.29 | 144 | 0.11 | 0.04 | 0.61 | 0.64 | 0.469 |  | 0.3503 | False | 0.103 | False | False | FAIL |
| EP | UNVERIFIABLE | 1.67 | 0.39 | 501 | 0.36 | 0.32 | 1.17 | 0.96 | 0.575 |  | 0.0145 | False | 0.223 | True | True | FAIL |
| SMA10 | UNVERIFIABLE | 2.33 | 0.39 | 84 | 0.61 | 0.59 | 1.18 | 1.21 |  | 0.0164 | 0.088 | False | 0.63 | False | False | FAIL |
| HALLOWEEN | UNVERIFIABLE | 3.15 | 0.57 | 172 | 0.45 | 0.42 | 0.83 | 0.94 |  | 0.094 | 0.0415 | False | 0.465 | True | False | FAIL |
| TSMOM | UNVERIFIABLE | 2.71 | 0.53 | 36 | 0.56 | 0.55 | 1.07 |  |  | 0.7692 | 0.1449 | False | 0.559 | False | False | UNDERPOWERED |
| TOM | UNVERIFIABLE | 3.65 | 0.4 | 372 | 0.4 | -0.08 | 1.17 | 1.15 |  | 0.0052 | 0.0105 | False | 0.341 | True | False | FAIL |
| MONDAY | UNVERIFIABLE | 7.0 | 0.39 | 420 | -0.04 | -1.0 | 0.65 | 0.59 |  | 0.0069 | 0.6077 | False | 0.001 | False | False | FAIL |

## Summary (written after the run; numbers above are the record)
- **0 of 16 PASS.** 14 FAIL, 2 UNDERPOWERED (PROF 24 OOS months, TSMOM 36). LOWBETA untestable (Addendum 1).
- **Reproduction:** MOM REPRODUCED (IS t 5.13 vs published 3.07; French 12-2 VW, 1.64%/mo vs JT 6-6 0.95%/mo). SIZE and VALUE PARTIAL (t 1.84 and 2.33; VW French vs the papers' EW/slope tests). 13 UNVERIFIABLE (no primary-source figure recorded); their rows are exploratory, not replication claims.
- **Closest calls:** EP passed T1 and T2 but not Holm (p 0.0145) or DSR (0.22). TOM had the lowest p (0.0105), but beating buy-and-hold failed and its Sharpe turns negative at stress costs. MOM beat the free baselines (alpha 1.2%/mo) but its mean CI crossed zero at some block length.
- **Decay (gross OOS mean / IS mean):** SIZE 0.50, VALUE 0.77, MOM 0.64, i.e. 23-50% lower out of sample, versus McLean-Pontiff's 26% (post-sample) / 58% (post-publication). STREV kept 2% of its IS mean; ASSETG turned negative.
- **Caveat on timing-rule reproduction t:** for TOM, MONDAY, SMA10 and HALLOWEEN the IS t is the t-stat of the strategy's own excess return, which includes the equity premium. It is not a test of the calendar effect itself; that is why those rows rely on T2 and the shift null.
- **Study-2 pool (pre-registered rule §7):** all 16 tested strategies (none PASS, none NOT_REPRODUCED); 13 flagged UNVERIFIABLE.
