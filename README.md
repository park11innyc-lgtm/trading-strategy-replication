# Do classic trading strategies still work? A pre-registered test

**Short answer: none of them passed.** Sixteen well-known published strategies were tested on the years after
their original papers, after trading costs and corrections for testing many ideas at once. Zero of sixteen
passed. None of nine planned combinations of them passed either.

Parker Levin, University of Miami. Working paper, not peer reviewed. Research only, not investment advice.

- **Paper:** [paper/PAPER_DRAFT_v1.md](paper/PAPER_DRAFT_v1.md)
- **Registrations, written before the tests:** [study 1](PREREG_STUDY1_v1.md), [study 2](PREREG_STUDY2_v1.md),
  [batch 2](PREREG_BATCH2_v1.md), [batch 3](PREREG_BATCH3_v1.md)
- **Results:** [study 1](results/BATCH1_RESULTS.md), [study 2](results/STUDY2_RESULTS.md),
  [currency momentum](results/BATCH2_FXMOM_RESULTS.md)

## What was found
| Test | Result |
|---|---|
| 16 stock and market-timing strategies, out of sample to 2012 | 0 passed; 14 failed, 2 had too little data |
| 9 planned combinations, on 2013-2022 data kept sealed until then | 0 passed |
| Best of 196,605 searched combinations | looked excellent on past data (Sharpe 1.09), failed on the sealed years |
| Currency momentum, 2011-2022 | failed |
| Intraday momentum and overnight returns (SPY), weak-close rule (QQQ) | not run: data cost |

## Limits to know before citing this
- For 13 of the 16 strategies the original published figure could not be confirmed before the run. Those
  results are **exploratory, not true replications**.
- The portfolios come from the Ken French Data Library, which builds them differently from many of the papers.
- The registration was private until now, so its timing cannot be independently verified.
- Trading costs are approximations.

## Data
No market data is included. The scripts download it from the
[Ken French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) and the
[Federal Reserve H.10 release](https://www.federalreserve.gov/releases/h10/hist/), and `data/*MANIFEST.json`
holds the file hashes. French's files are revised every year, so results can shift slightly.

## Run it
```bash
pip install -r requirements.txt
python -m pytest tests          # synthetic data only
python tools/check_paper.py     # compares the paper's tables with the result files
```
The full steps are in Appendix A of the paper.
