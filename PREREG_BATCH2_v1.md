# Pre-registration — Batch 2: intraday and FX strategies on Dukascopy data

Registered 2026-12-20, before any Dukascopy data was downloaded. Source: the data tool in the author's reel
(`CANDIDATES_BATCH2_v1.md`).

**Isolation from studies 1 and 2.** This batch cannot change their verdicts:
- study 1's verdicts (`ad74374`) and study 2's pool and verdict (`5caa4a7`, `b463e77`) are committed;
- batch 2 is its own Holm family of 3;
- its strategies never enter the study-2 combinations;
- it uses a different dataset, so the spent French holdout is not reused.
The cumulative trial count for its DSR includes the earlier trials, which only makes batch 2 stricter.

## Data
`dukascopy-node` CLI, pinned at v1.52.0 (npm, MIT, published since 2019-08). It downloads Dukascopy's own
bid/ask quotes, which are one broker's feed, not a consolidated tape.
- **Use:** Dukascopy's terms of use govern the data. Read them before the first download. Never
  redistribute raw files; ship the fetch command and SHA-256 hashes only.
- **Cut-off:** nothing after 2022-12-31 is written, so the KISS window stays unread.
- **Timestamps:** UTC. Convert with daylight-saving rules for New York and check spring and autumn
  transitions by hand. The reel itself noted a DST clock error in another free source.
- **Survivorship:** none for FX majors or index CFDs. "USA500" is a CFD, not the cash index or SPY: its
  overnight quotes include CFD financing and spreads.

## Strategies (fixed rules, no fitting)
| Id | Paper | Rule | Registered IS | OOS |
|---|---|---|---|---|
| IMOM | Gao, Han, Li & Zhou (2018) JFE, "Market intraday momentum" | sign of the return from prior 16:00 ET to 10:00 ET → hold USA500 15:30-16:00 ET in that direction | paper 1993-2013; data from 2011, so IS = 2011-2013 | 2014-01 → 2022-12 |
| FXMOM | Menkhoff, Sarno, Schmeling & Schrimpf (2012) JFE, "Currency momentum strategies" | 9 G10 currencies vs USD; long the 3 highest, short the 3 lowest prior-1-month returns; monthly | paper 1976-2010; data from 2003, so IS = 2003-2010 | 2011-01 → 2022-12 |
| OVN | Cliff, Cooper & Gulen (2008), "Return differences between trading and non-trading hours: like night and day" (SSRN 1004081) | hold USA500 16:00 → 09:30 ET, flat 09:30 → 16:00 | paper 1993-2006; no overlap with data, so UNVERIFIABLE | 2011-01 → 2022-12 |

**Costs:** each trade pays the recorded spread (buy at ask, sell at bid), plus a stress case at 2× spread.
FXMOM carry (interest differentials) is ignored, which biases the strategy toward passing; stated here.

## Tests
Same as study 1 (`PREREG_STUDY1_v1.md` §4-7):
- reproduction rule on IS where a primary-source figure is recorded before the run;
- T1 at blocks 5/21/63 days for IMOM and OVN, 3/6/12 months for FXMOM, plus the circular-shift null for
  IMOM and OVN;
- T2 against the paired Sharpe of buy-and-hold USA500 for IMOM and OVN, and against the dollar-index
  return for FXMOM;
- Holm over the 3;
- DSR ≥ 0.95 with N = 28 (16 + 9 + 3; N = 196,633 including the search arm, reported as a sensitivity).
Verdicts: PASS / ATTRIBUTED / FAIL / UNDERPOWERED / NOT_REPRODUCED / UNVERIFIABLE as in study 1. No
holdout split, because there are no combinations to fit.

## Not yet done (before the run)
1. Record published figures from the three papers in `rep/published.csv` (a new commit before the run).
2. Write `rep/batch2.py` and known-answer tests on synthetic minute data; commit them before the first download.
3. Read Dukascopy's terms of use; download with the pinned CLI; hash the files.

Fails if: any batch-2 result is computed before steps 1-2 are committed, or a batch-2 number is used to
revise study 1 or study 2.

## Addenda
**Addendum B2-1 (2026-12-20, before any Dukascopy download).**
- **OVN shift null dropped.** OVN holds the same position every day, so a day-level circular shift is
  meaningless and would fail it by construction. OVN is judged on T1, T2, Holm and DSR.
- **Figures recorded** in `rep/published_b2.csv`. FXMOM is from the JFE article; IMOM is from the authors'
  2015 working-paper draft (journal version not read); OVN is UNCONFIRMED.
- **Code and tests committed:** `rep/batch2.py` and `tests/test_batch2.py`, using 30-minute bars for
  USA500, since every rule time sits on that grid. Tests cover a planted intraday edge (found, and it beats
  the shift null), noise (not significant), DST alignment, spread charging and USDxxx inversion.

**Status: ON HOLD, not run.** Dukascopy's terms of use (dukascopy.com legal pages, §3 "Restrictions on
Use", read through a summarising fetch and still to be checked word for word) restrict access by automated
tools, limit use to non-commercial private use, and bar republishing analysis. A bulk download for a public
paper is likely outside those terms. Batch 2 runs only on a source whose licence allows it, or after the author
reads the terms and decides. Changing source is a new addendum before any data is loaded; the rules above
are data-agnostic. The registration is kept as written.

**Addendum B2-2 (2026-12-22, source change; before any batch-2 return was computed).** the author wants results
he can share, so batch 2 leaves Dukascopy. Its terms, now read word for word, allow only "personal,
non-commercial use" and ban any "bot" or "program" without "prior express written consent".

*FXMOM: runs now on Federal Reserve H.10 noon rates (public domain, cite the Board).*
- Same 9 currencies and rule. Euro before 1999 = Deutsche mark at 1.95583. Only dates, row counts, gaps and
  the largest one-day moves were inspected.
- IS becomes the paper's own sample, 1976-01 to 2010-01 (H.10 starts in 1971; Dukascopy started in 2003).
  OOS stays 2011-01 to 2022-12.
- H.10 has no bid/ask. Cost = 3 bps per unit traded, stress 6 bps (assumed, not measured).
- Spot returns only. The published figure includes interest differentials, 48 currencies and Newey-West
  errors. Omitting interest can bias either way; the earlier claim that it favours a pass is withdrawn.
- The family stays 3 although FXMOM runs first: Holm threshold fixed at 0.05/3 whatever the others do.
- DSR: N = 28, var_SR = 1/T (sampling variance under no skill), since one strategy has no cross-section.

*IMOM and OVN: move to SPY from FirstRate Data; not run until the file is bought.*
- Its licence permits published academic papers if raw data is not redistributed. Bars start 2000-01-03.
- IS: IMOM 2000-01 to 2013-12; OVN 2000-01 to 2006-12. OOS unchanged (2014-01 and 2011-01 to 2022-12).
- Trade bars, no quotes: 1 bp per side, stress 2 bps. Overnight returns use dividend-adjusted prices.

**Addendum B2-3 (2026-12-22): NOT RUN, data cost.** The author decided not to buy the FirstRate Data files
($199.95 per ticker). IMOM and OVN (SPY) are therefore not run. No data was loaded and no return was computed. This is a missing result, not a FAIL.
The registration stands if the data is ever obtained. FXMOM's Holm threshold stays 0.05/3.
