# FXMOM (currency momentum): FAIL
Registered in `e51efab` before the run. Data: Board of Governors of the Federal Reserve System, H.10 noon rates.

| | 1976-01 to 2010-01 (paper's sample) | 2011-01 to 2022-12 (after) |
|---|---|---|
| Months | 409 | 144 |
| Mean per month, before costs | +0.277% (published: +0.788%) | -0.007% |
| Mean per month, after costs | not reported | -0.086% |
| t-stat, before costs | 2.24 (published: 5.31) | -0.05 |
| Sharpe, annual | 0.38 before costs | -0.17 after costs; -0.32 at double costs |

Reproduction: PARTIAL. Out-of-sample p = 0.72 (needed 0.05/3); Deflated Sharpe 0.004 (needed 0.95).
The loss after 2011 does not depend on the cost assumption: the mean is already about zero before costs.

Limits: 9 G10 currencies against the paper's 48; spot returns only, no interest differentials; costs assumed
(3 bps per unit traded), not measured. This is a test of a G10 spot version, not of the paper's full portfolio.

Check: a separate plain-Python script, sharing no code with `rep/`, gave the same months, means, t-stats and
Sharpe ratios for both periods. The p-value and Deflated Sharpe were not independently recomputed.
