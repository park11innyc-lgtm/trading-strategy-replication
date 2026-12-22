# Pre-registration — Batch 3: items from the author's notes (intake 2026-12-20)

Registered 2026-12-20, before any data for these items was loaded. Source: the author's notes. Batch 3 is its own Holm family. It never enters the
study-2 combinations and cannot change studies 1-2 or batch 2.

## B3-IBS: internal bar strength mean reversion (QQQ)
- **Claim** (reel instagram.com/reel/DhDSD6URMuc; vendor's own backtest, not peer-reviewed): on NQ
  2016-2026, buying when IBS < 0.10 and exiting at the first close with IBS > 0.5 wins 71% of trades, with
  profit factor 2.30 and 11 of 11 years profitable.
- **Earliest public write-up:** Pagonidis, A. (2014), "The IBS Effect: Mean Reversion in Equity ETFs",
  NAAIM Wagner Award paper. Citation and figures to be confirmed from the paper before the run; until then
  reproduction is UNVERIFIABLE.
- **Rule:** IBS = (close − low) / (high − low); days with high = low are skipped.
  - Variant A (vendor's): buy at the close of a day with IBS < 0.10; sell at the close of the first later
    day with IBS > 0.5. This assumes the close is tradable once IBS is known, which a market-on-close order
    cannot do exactly, so A is optimistic by construction.
  - Variant B (honest): buy at the next open; sell at the open after the exit signal.
  - Long only; one position at a time; cash earns the T-bill rate (French daily RF).
- **Costs:** 2 bps per side (stress 5 bps).
- **Windows:** data from QQQ's inception (1999-03) to 2022-12-31; nothing later is loaded (KISS window).
  - IS = inception → 2013-12 (before the 2014 write-up);
  - OOS = 2014-01 → 2022-12, which is the verdict window;
  - vendor-claim check on 2016-2022 (overlap with the claim): win rate, profit factor, profitable years.
- **Tests:**
  - T1 at blocks 5/21/63 days;
  - circular-shift null on the daily position;
  - T2: paired Sharpe against buy-and-hold QQQ, and alpha on QQQ's daily return;
  - Holm over {A, B};
  - DSR ≥ 0.95 with N = 30 (16 + 9 + 3 + 2).
  - B is the variant that counts. A is reported for comparison with the claim and can only be "consistent
    with the claim", never a PASS.
- **Data: OPEN.** The rule needs licence-clean daily OHLC for QQQ or NDX from 1999. FRED has closes only.
  Yahoo (yfinance) and Stooq allow personal use but restrict automated access and redistribution, the same
  problem that put batch 2 on hold. Decision needed: either an internal-only run on personal-use data,
  excluded from any public paper, or a licensed source.

## B3-0DTE: lottery put verticals (registered for completeness; not runnable here)
- **Claim** (reel instagram.com/reel/DhK2q_KBr7y): at 10:30 ET, buy the 5-point 0DTE SPX/ES put vertical
  with about 2% implied probability and hold to the close. The creator concedes about 97% expire worthless
  and states no expectancy.
- **Test:** realised hit rate × payout − debit − half-spreads, per trade, with a block-bootstrap CI;
  PASS needs the CI above zero.
- **Not runnable:**
  - SPX options with daily expiries exist only since 2022, so a test would sit almost entirely in the
    KISS-reserved window (2023 onward);
  - quotes need paid data (the earlier SPY 0DTE study, `research/odte/`, had trade prints only and no
    bid/ask).
- Parked until KISS ends or a licensed quote history exists. Related prior result: the SPY 0DTE straddle
  study (2026-11-02) found no provable edge.

[A section about an unrelated private project was removed from the public copy.]

Fails if: a batch-3 result is computed before this file and the batch-3 code are committed, data after
2022-12-31 is loaded, or variant A is reported as a pass.

## Addenda
**Addendum B3-1 (2026-12-22, before any data was loaded).** B3-IBS uses QQQ daily bars from FirstRate Data
(licence permits published academic papers; raw data not redistributed). Its history starts 2000-01-03, so
IS = 2000-01 to 2013-12. OOS and every rule are unchanged. Not run until the file is bought.

**Addendum B3-2 (2026-12-22): NOT RUN, data cost.** The author decided not to buy the FirstRate Data files
($199.95 per ticker). B3-IBS (QQQ) is therefore not run, and its code was not written. No data was loaded and no return was computed. This is a missing result, not a FAIL.
The registration stands if the data is ever obtained.
