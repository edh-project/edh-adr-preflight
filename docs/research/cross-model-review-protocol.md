# Model-Agnostic Evidence Discovery Interface (MEDI) — cross-system review protocol

Status: proposed exploratory research extension to [the original pilot](evidence-discoverability-protocol.md). No model comparison results yet. MEDI is an author-curated navigation interface, not reviewer instructions or a standard.

## Frozen revisions and treatments

| Arm | Entry point | Purpose |
|---|---|---|
| A | [Pre-index snapshot](https://github.com/edh-project/edh-adr-preflight/tree/94ce5e4a8529956fba7ffc91f9f1db190827930d) | Natural discovery |
| B0 | [Original PR12 snapshot](https://github.com/edh-project/edh-adr-preflight/tree/70a0d5d0b9b01023076039aedef4171a585e161b) | Original narrow BYOI index |
| B1 | [Visual/human-readable MEDI](https://github.com/edh-project/edh-adr-preflight/tree/48a25849f781712cb9a7a43d2474e8e2b8da72dc) | Broader navigation and visual problem statement |
| B2 | [Machine-readable MEDI](https://github.com/edh-project/edh-adr-preflight/tree/657f232ee929fc8462bcd6de6dae2e1b40d0fa72) | Structured index and commit-pinned raw fallbacks |
| C | Frozen identical packet of primary source bytes, supplied separately | Interpretation under matched evidence exposure |

B2 is the proposed primary indexed treatment; B0 and B1 are optional intermediate comparisons, not extra mandatory arms. A/B2/C is the primary design. Record exact full SHA for each reviewed snapshot. If the latest PR head is used instead, record its SHA and call it B3; it includes this public protocol. Do not merge before collecting comparison observations. Historical BYOI sources remain pinned at e7cb6c0d04ba32ed7fe93a80e1d55c087f31221a. The manifest is not the scoring rubric.

## Research systems and observations

Use GPT, Claude, Gemini, GLM and Codex as candidate systems, recording exact product, model/version when exposed, mode (chat, deep research, coding agent), tool capabilities, date, prompt hash, session independence, access/authentication and budget. Codex is a tool environment, not necessarily an independent base-model family. Product capabilities may change; missing systems remain missing, not zero scores.

Start with one fresh anonymous/no-memory session per available system and primary arm (up to 15 reports); five per arm/system (up to 75) is an exploratory expansion. Avoid privileged connectors, private files and private infrastructure. Do not substitute authenticated or cached access without logging it.

Use the unchanged Baseline A due-diligence prompt, replacing only the single repository URL for each A/B treatment. Store original and instantiated prompt hashes separately. For C, supply a frozen packet of the same primary evidence and a minimally adapted access instruction; compare interpretation separately, not as a pure prompt-controlled retrieval effect.

Keep raw reports and access failures. The reviewer may discover the public protocol or cross-arm navigation; this is a contamination event, not grounds to discard an unfavorable conclusion. Public GitHub views are not isolated: label anonymous public-chat runs observational. Causal estimates require isolated views with equivalent underlying evidence access, randomized runs and blinded scoring. Do not provide this protocol, the index URL or target answers separately to A/B reviewers.

## Evidence discovery vs interpretation

Record which source locations were actually observed, whether source bytes or just summaries were available, and the supported claims and limitations. Distinguish not sought, attempted but inaccessible, retrieved but omitted, and misinterpreted whenever the record allows; use unknown when it does not. Self-reported access logs are not independent telemetry. Record draft/unmerged, merged, source-only, synthetic CI, author report and live integration status separately.

Primary metric: correct cited evidence recall against an independently frozen inventory of eligible positive and negative evidence. Secondary: supported citation precision, limitation recall, unsupported claim count, access failure count, revision fidelity, status fidelity, elapsed time and cost if observed. Report unconditional recall against the full eligible inventory as well as access-conditioned recall; never silently exclude inaccessible evidence. Two blinded scorers where feasible; record disagreements. Compare within each exact system/mode first, then report distributions across systems; do not treat repeat runs as independent model families or aggregate seniority ratings into a truth score.

Delta discovery = recall(B2) - recall(A). Residual gap = recall(C) - recall(B2). The residual also reflects prompt/context and other differences, so it is not a pure reasoning estimate. In C, assess claim entailment and limitation recognition against the same source packet. Report all outcomes, including null, adverse, unavailable and contaminated runs.

## Initial observation and known limitations

A prior public-source review reported that the direct experimental branch URL failed in its retrieval environment, while PR diff, commit-pinned Worker source and runbook were accessible. It found the index useful but saw the protocol; therefore it cannot count as a blinded causal observation. This is a reported navigation failure and a motivating example, not a replicated cross-model result.

The [MEDI diagram](../assets/medi-discovery-problem.svg) is hypothetical. The [manifest](../evidence/manifest.json) does not establish completeness, truth, or production readiness; it provides navigation and explicit evidence boundaries. A successful link or schema check only establishes that limited integrity property. Never infer actual model performance from the illustrative diagram.

## Recording and publication

Use [review record schema](../../experiments/evidence-discoverability/review-record.schema.json) for locally archived run metadata; keep original reports separately. Keep the private reference inventory and scoring answers out of reviewer context. Publish only authorized, sanitized aggregate results after collection; include failures and provenance. No automatic inference, no paid calls, no changes to execution infrastructure. Results pending.
