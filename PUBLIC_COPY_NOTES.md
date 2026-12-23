# How this public copy differs from the private original

The study was run in a private local repository. This copy has the same commits, in the same order, with the
same commit dates. These things were changed throughout the history, and nothing else:

- the commit email was replaced with a GitHub no-reply address;
- local file paths, a private share link and a few notes about unrelated private projects were removed, and
  the author's first name in working notes now reads "the author";
- two files of month-by-month strategy returns were left out, because they are derived from the Ken French
  data, which is not redistributed here. The scripts recreate them;
- because those edits change every commit id, ids quoted in files and messages were updated to match.

No rule, window, threshold, result or verdict was changed.

| Original commit | Public commit | Step |
|---|---|---|
| `8ea3f2e2b8` | `bcf3702b0a` | Pre-register study 1: 17 published strategies, battery, tolerance, sealed 2013-2022 holdout |
| `dce2be90eb` | `8a604a8bb6` | Batch-2 candidates: dukascopy-node data source from the author's reel; no registered file changed |
| `a705a8fac5` | `32bda81a74` | Addendum 1: drop LOWBETA (beta portfolios start 1963), commit data manifest; before any run |
| `8cba8a02a0` | `ad743744c0` | Batch 1 results: 0/16 pass after costs and Holm/DSR; MOM reproduced, SIZE/VALUE partial |
| `89a90c89e8` | `5caa4a7dc7` | Pre-register study 2: combine study-1 losers (9 primary combos, 196,605-combo search arm, Holm+SPA+DSR), before any holdout read |
| `6f65bfc36e` | `1c30acfad4` | Unlock sealed holdout for the single study-2 run |
| `7f4e6797f2` | `b463e776f5` | Study 2 verdict: losers do not combine into a winner (0/9; SPA p 0.152); search-arm best fails on holdout |
| `a56dc20252` | `dcfe5ce9c8` | Paper draft v1 (local, unpublished) and batch-2 pre-registration (separate family, cannot change study 1/2) |
| `0a3dfe8aa1` | `b279cefa0e` | Paper: state the noise known-answer check exactly |
| `4672d592e3` | `5858ce053c` | Batch 2: figures, code, known-answer tests, Addendum B2-1; run on hold (Dukascopy terms restrict automated download and republishing) |
| `974023efa6` | `0feae3db0e` | Pre-register batch 3 (IBS mean reversion, 0DTE put verticals) from the author's notes; data open, 0DTE parked (KISS window, paid quotes) |
| `007ca673b1` | `e51efab833` | Addenda B2-2 and B3-1: move to publishable data (Fed H.10 for FXMOM, FirstRate for the rest); FXMOM runner and tests, before any return |
| `2e84cfe134` | `450ce75540` | FXMOM verdict: FAIL out of sample (net Sharpe -0.17, p 0.72); partial reproduction in the paper's sample |
| `138a2ea6d0` | `29b6215bf3` | Close out: IMOM, OVN and IBS recorded as not run (data cost); paper adds the extension, table checker, checked citations |
| `e76c200a7c` | `0a156e09da` | Prepare for publication: checked last three citations, private-registration limit, README |
