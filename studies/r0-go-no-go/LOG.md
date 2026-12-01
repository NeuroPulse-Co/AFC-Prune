<!-- Lab log for study `r0-go-no-go`. Newest entry first.
     Add an entry with `record.py log r0-go-no-go`; the format is in standards/RECORDS.md. -->

# 2026-12-01 — NO-GO on both routes: PGI becomes one interchangeable score
Study: r0-go-no-go · Author: Dewmina Wijekoon · Host: laptop · Commit: 3f1a545 · Runs: none (scored from s1-baselines 20261130-1658-server-gradient-resume2 and s2-afc-beyond-logits 20261129-2156-server-fidelity)

## Run
| What | Command or run id | Result |
|---|---|---|
| Score both routes | `python experiments/s2_analyse.py --s1 studies/s1-baselines/results --s2 studies/s2-afc-beyond-logits/results --out … --csv-dir studies/s2-afc-beyond-logits/results --r0-dir studies/r0-go-no-go/results` | `results/verdict.json`, `results/r0_paired.csv` |
| Tests for the new accuracy-route function | `pytest tests` | 79 passed |

## Findings
- Accuracy route, T1fc: the best simple score is batch-norm scale. d = −1.22, −3.20, −1.50, mean −1.97, so it fails (needs a mean ≥ −1.0 and each ≥ −2.0).
- Accuracy route, T4: the best simple score is L1. d = −1.14, −1.72, +0.38, mean −0.83, so it passes. Both tiers were required, so the route fails.
- Structure route, T1r: the best simple score is Taylor importance. d = −0.091, −0.026, −0.136 in contrast similarity, mean −0.084, so it fails (needs each ≥ +0.05). PGI's mean contrast similarity (0.811) is no higher than random filters' (0.79 to 0.83).
- Overall NO-GO, as pre-registered: PGI becomes one interchangeable score in W3 and W4.
- `r0_accuracy` was added to `s2_analyse.py` after the results arrived. It applies the pre-registered rule mechanically and matches the first hand computation exactly.

## Next
- [ ] The owner confirms the closing verdict; the team chooses the AFC framing with S2's result (plan, research section).

# 2026-11-29 — Success criterion approved before any gradient result was read
Study: r0-go-no-go · Author: Dewmina Wijekoon · Host: laptop · Commit: a1b2dcd · Runs: none

## Run
| What | Command or run id | Result |
|---|---|---|
| Approve the success criterion in study.yaml | none | approved by the owner |

## Findings
- The criterion is pre-registered: the S1 gradient tiers were still running on the server when it was approved, and no gradient result had been read. The server backup in `s1-baselines/results/server-backup-20261129/` was copied but not opened.
- Accuracy route: paired per-network difference d = PGI minus the best simple score, at 75.8% removed, tiers T1fc and T4; GO if mean d ≥ −1.0 and every d ≥ −2.0 in both tiers. Structure route: contrast similarity at least 0.05 higher on average and on every network (T1r).

## Next
- [ ] When the S1 gradient run ends, compute both routes and close this study with its verdict.
- [ ] The structure route needs the contrast similarities computed for S2.
