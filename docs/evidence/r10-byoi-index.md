# R10 BYOI evidence index

Historical snapshot: 2026-11-28. Experimental [PR #10](https://github.com/edh-project/edh-adr-preflight/pull/10), not a claim of merged functionality.

| ID | Observation | Source | Evidence boundary |
|---|---|---|---|
| E01 | HMAC v2 binds timestamp, nonce, method, path, body and bearer digest | [Worker source](https://github.com/edh-project/edh-adr-preflight/blob/e7cb6c0d04ba32ed7fe93a80e1d55c087f31221a/experiments/r10/byoi/worker.mjs) | Source inspection; not authenticated runtime acceptance |
| E02 | Explicit diagnostic and benchmark gate selection; unknown gate fails closed | [Worker source](https://github.com/edh-project/edh-adr-preflight/blob/e7cb6c0d04ba32ed7fe93a80e1d55c087f31221a/experiments/r10/byoi/worker.mjs) | Source inspection |
| E03 | Transactional nonce rejection and nine-admission cap per selected object | [Worker source](https://github.com/edh-project/edh-adr-preflight/blob/e7cb6c0d04ba32ed7fe93a80e1d55c087f31221a/experiments/r10/byoi/worker.mjs) | Source inspection; deployed persistence not established |
| E04 | Bounded private VPC forwarding, request and response limits | [Worker source](https://github.com/edh-project/edh-adr-preflight/blob/e7cb6c0d04ba32ed7fe93a80e1d55c087f31221a/experiments/r10/byoi/worker.mjs) | Source inspection; transport success not established |
| E05 | Worker deployment and binding configuration reported by operator | [Recovery runbook](https://github.com/edh-project/edh-adr-preflight/blob/e7cb6c0d04ba32ed7fe93a80e1d55c087f31221a/experiments/r10/byoi/RECOVERY-RUNBOOK.md) | Historical operator transcript, not independent attestation |
| E06 | Unsigned public ingress request reported rejected with HTTP 403 | [Recovery runbook](https://github.com/edh-project/edh-adr-preflight/blob/e7cb6c0d04ba32ed7fe93a80e1d55c087f31221a/experiments/r10/byoi/RECOVERY-RUNBOOK.md) | Negative test only; no authenticated inference result |
| E07 | Recovery procedure and explicit missing backup inventory | [Recovery runbook](https://github.com/edh-project/edh-adr-preflight/blob/e7cb6c0d04ba32ed7fe93a80e1d55c087f31221a/experiments/r10/byoi/RECOVERY-RUNBOOK.md) | Documentation; blank-machine restoration not demonstrated |

## Limitations

Authenticated end-to-end inference, live replay/quota persistence, nine-trial benchmark artifacts and disk-independent gateway restoration are not established by these sources. The runbook contains historical checkpoints; later entries supersede earlier deployment statuses. Current ingress state is not verified here. No production readiness, cost advantage or candidate seniority conclusion follows from this index.

The links identify existing evidence, not new tests. See [existing engineering roadmap](https://github.com/edh-project/edh-adr-preflight/wiki/Engineering-Evidence-and-Development-Roadmap) for broader project context.
