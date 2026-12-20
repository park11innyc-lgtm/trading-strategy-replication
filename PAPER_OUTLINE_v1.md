# Paper outline (draft, not for publication without the author's yes)

Working title: **"Published, Replicated, Decayed — and Recombined? A Pre-Registered Test of 17 Classic Trading Strategies and of Combining the Failures"**
Format: SSRN working paper (q-fin.PM / q-fin.ST on arXiv), ~20 pages + online appendix with code and hashes.
No dollar P&L, no affiliation beyond the university, research only.

## Abstract (fill after results)
One paragraph: N strategies, free public data, reproduction rate, out-of-sample survival after costs and
correction, the combination result on a sealed 2013-2022 holdout, and the one-sentence answer.

## 1. Introduction
- The factor zoo (Harvey, Liu & Zhu 2016): hundreds of claimed predictors, t > 3 hurdle.
- Replication work: Hou, Xue & Zhang (2020) "Replicating Anomalies"; Chen & Zimmermann (2022) Open Source
  Asset Pricing; McLean & Pontiff (2016) decay; Jensen, Kelly & Pedersen (2023) "Is there a replication crisis".
- Gap this paper fills: (i) pre-registration committed before data load, with a hash trail; (ii) a uniform
  battery borrowed from model evaluation (no-skill null, free baselines, block-bootstrap CIs) applied to
  classic cross-sectional AND retail/calendar rules; (iii) the question practitioners ask next — "can the
  losers be combined into a winner?" — answered with a correction for every combination tried.
- Contribution list, 3 bullets.

## 2. Pre-registration and design
- Timeline with commit hashes: registration → data fetch (sha256) → batch-1 run → study-2 registration → holdout.
- Periods: IS / post-sample / post-publication / sealed holdout; KISS-style cut at 2022-12.
- Reproduction tolerance and why it is wide (French data revisions, VW vs EW).

## 3. Data
- Ken French library; Chen-Zimmermann signals (batch 2); per-dataset survivorship and look-ahead table.

## 4. Strategies (Table 1)
Id, paper, sample, construction on public data, mismatch note, cost tier.

## 5. Battery
T1 no-skill null, circular-shift null for timing, T2 free baselines, T3 Holm + DSR, T4 decay. Known-answer
validation on synthetic data (noise never survives Holm; planted Sharpe-1 edge passes).

## 6. Study 1 results
- Table 2: reproduction status vs published figure.
- Table 3: OOS Sharpe net / stress, decay ratios, T1-T3, verdict.
- Figure 1: IS Sharpe vs OOS Sharpe scatter, 45° line, McLean-Pontiff decay lines.
- Comparison of our decay with 26% / 58%.

## 7. Study 2: combining the failures
- Pool fixed by study-1 verdicts. Methods: equal-weight, inverse-vol, stacking; fit on pre-2013 only.
- Data snooping: count of every combination tried; Hansen SPA / White RC p; DSR with N = combinations.
- Diversification arithmetic: predicted SR_p = SR̄·√(N/(1+(N−1)ρ̄)) vs realized (model-wringer combine).
- Holdout result, one read.

## 8. Discussion
- Why "losers" can combine (low correlation, small positive means) and why that is usually snooping.
- Limits: VW French portfolios only, approximate costs, no short-sale constraints, US only.

## 9. Conclusion

## Appendix
- A: full pre-registration text and addenda with hashes. B: code and data manifest. C: every trial in the ledger.
