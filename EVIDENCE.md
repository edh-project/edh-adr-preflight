# Model-Agnostic Evidence Discovery Interface (MEDI)

Experimental documentation interface, not a standard or a production capability. The same repository URL can yield different evidence exposure through search, browser, API, Git checkout or agent tools. Draft PRs, unmerged branches, expired artifacts and inaccessible pages are particularly relevant. The illustration is hypothetical; it does not rank the systems shown.

![Identical repository URL, different hypothetical evidence subsets and reviews](docs/assets/medi-discovery-problem.svg)

## Public evidence navigation

[Machine-readable evidence manifest](docs/evidence/manifest.json) · [JSON Schema](docs/evidence/manifest.schema.json)

For GitHub UI access failures, the manifest provides commit-pinned blob and raw URLs for file sources. Workflow and Wiki links are separately identified as mutable records or potentially inaccessible artifacts. This is a fallback, not a guarantee of accessibility. Selected pinned file URLs are also visible as text. Manifest version 2.0 records `sha256` and `byte_count` for pinned files only, measured over exact committed bytes; these fields do not attest to the accuracy of the associated claims.

- [R10 BYOI evidence index](docs/evidence/r10-byoi-index.md): source inspection, operator observations and explicit gaps.
- ADR preflight implementation: <https://github.com/edh-project/edh-adr-preflight/blob/70a0d5d0b9b01023076039aedef4171a585e161b/preflight.py>
- PR admission: <https://github.com/edh-project/edh-adr-preflight/blob/70a0d5d0b9b01023076039aedef4171a585e161b/pr_preflight.py>.
- Matched-pair local evidence: <https://github.com/edh-project/edh-adr-preflight/blob/70a0d5d0b9b01023076039aedef4171a585e161b/docs/evidence/adr-live-matched-pair.md>.
- R10 research: <https://github.com/edh-project/edh-adr-preflight/blob/70a0d5d0b9b01023076039aedef4171a585e161b/docs/research/r10/README.md>
- Hosted inference: <https://github.com/edh-project/edh-adr-preflight/blob/70a0d5d0b9b01023076039aedef4171a585e161b/docs/research/r10/evidence/first-hosted/README.md>
- Hosted repeat: <https://github.com/edh-project/edh-adr-preflight/blob/70a0d5d0b9b01023076039aedef4171a585e161b/docs/research/r10/evidence/hosted-repeat/README.md>.
- [Public fixture CI](https://github.com/edh-project/edh-adr-preflight/actions/runs/45622863474) and [expected rejection](https://github.com/edh-project/edh-adr-preflight/actions/runs/45569140916).
- [Governed MCP reference](https://github.com/edh-project/edh-mcp) and [synthetic acceptance run](https://github.com/edh-project/edh-mcp/actions/runs/45615956732).
- [Engineering roadmap](https://github.com/edh-project/edh-adr-preflight/wiki/Engineering-Evidence-and-Development-Roadmap), [research portfolio](https://github.com/edh-project/edh-adr-preflight/wiki/A-SDLC-Research-Portfolio) and [open experimental PR #10](https://github.com/edh-project/edh-adr-preflight/pull/10).

The index is author-curated navigation, not independent attestation, a complete inventory, or instructions to a reviewer. Evidence can support negative conclusions. A successful CI run is not proof of live integration; a draft is not merged functionality. Reviewers retain independent judgment. No evaluation result is claimed.

## Research reproducibility

[Original pilot protocol](docs/research/evidence-discoverability-protocol.md) · [Cross-system review protocol](docs/research/cross-model-review-protocol.md) · [Review metadata schema](experiments/evidence-discoverability/review-record.schema.json). These documents describe proposed research, not instructions to independent reviewers. No cross-system comparison has been completed.
