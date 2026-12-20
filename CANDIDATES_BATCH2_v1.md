# Batch-2 candidates (not registered; batch 1 at bcf3702 is unchanged)

Adding anything here needs a dated prereg addendum and its own Holm family before it runs. DSR's N counts all batches.

## Sources the author sent
| Date | Source | What it is | Strategies/papers named | Use |
|---|---|---|---|---|
| 2026-12-20 | Instagram reel (share link removed) (watched: frames + local transcript, not caption-only) | Promotes **dukascopy-node** (npm, MIT, created 2019-08, v1.52.0 = the version in the reel; GitHub Leo4815162342/dukascopy-node). Free CLI for Dukascopy tick + OHLC data with **bid and ask**, 1,506 instruments; 1-minute data from 2003 for major FX and gold, 2011 for S&P 500/Nasdaq CFDs, 2013 for DAX. It also says the HistData file from the creator's earlier post has its clock off by an hour for a few weeks most years since 2019 (a DST bug) | None. No strategy or paper is named | Data source for intraday and FX strategies (below). Its bid/ask feeds the real-spread cost model in place of the flat cost tiers |

### Dataset risks (dukascopy-node)
- One broker's own quotes, not a consolidated tape. Index "S&P 500/Nasdaq" are CFDs from 2011, not the cash index.
- Spread and liquidity regimes vary by year. Use the bid/ask actually recorded, never mid ± a constant.
- No survivorship issue for FX majors. Timestamps are UTC: check the daylight-saving handling (the reel's own point about HistData).
- Data is re-downloadable but has no version or sha256 from the vendor: hash at fetch time, as for French.
- Overlaps the KISS window (2023+): cut at 2022-12-31 like batch 1.

## Candidate strategies this data unlocks (citing the original papers)
- Intraday momentum on index futures/CFDs: first half-hour return predicts last half-hour. Gao, Han, Li & Zhou (2018) JFE "Market intraday momentum".
- FX time-series momentum: Moskowitz, Ooi & Pedersen (2012) JFE; Menkhoff, Sarno, Schmeling & Schrimpf (2012) JFE "Currency momentum strategies".
- FX carry needs interest-rate data (FRED), not just Dukascopy: Lustig, Roussanov & Verdelhan (2011) RFS.
- Turn-of-the-month / overnight vs intraday split on index CFDs: Lou, Polk & Skouras (2019) JFE "A tug of war: overnight versus intraday expected returns".
