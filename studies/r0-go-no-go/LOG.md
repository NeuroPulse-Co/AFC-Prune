<!-- Lab log for study `r0-go-no-go`. Newest entry first.
     Add an entry with `record.py log r0-go-no-go`; the format is in standards/RECORDS.md. -->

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
