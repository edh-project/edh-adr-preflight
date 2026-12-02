# Evidence-Gated Completion in Agentic SDLC — public ERR dashboard

![Historical reproduction dashboard](err-dashboard.svg)

**Status:** public presentation candidate; origin is an operator-reported local historical run, not an authenticated export from the private evidence repository.

[Machine-readable disclosure manifest](manifest.json) · [Pinned public source revision](https://github.com/edh-project/edh-adr-preflight/tree/95d90a64ce972df0adbcbc18cb566d7fa1b41f0d)

The operator-reported run reproduced 11 contradicted checks and 5 unverified claims, alongside 17 matches. The historical reproduction passed; the bounded ERR acceptance gate blocked. The 2,770-byte absolute group-count discrepancy is a sum of report-level deviations, not a measurement of corrupted source bytes.

| Contradiction category | Count |
| --- | ---: |
| Group byte counts | 4 |
| File extension counts | 3 |
| Internal consistency | 1 |
| Source quotation discrepancies | 3 |
| Unverified execution claims (separate from contradictions) | 5 |

## Disclosure boundary

Only allowlisted aggregates, an opaque historical report identifier and public Git references are published. No private source document, trace, private URL, credential or original provider report is included. A manifest digest identifies published bytes, not proof of origin or independent verification. A later owner-approved export from the actual report must be treated as a new publication, not retroactively represented by this preview.

The public CI candidate checks the internal consistency of the manifest, renders the dashboard and publishes a job summary. It cannot validate private evidence, authenticate provider-side computations, or grant engineering acceptance. No cross-repository credential is required. Historical reproduction and acceptance are distinct states.
