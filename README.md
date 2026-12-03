# EDH ADR Preflight

**Catch incomplete architecture decisions before implementation.** When a developer opens a pull request that changes an architecture decision record (ADR), GitHub Actions checks it using the rules from the base revision and saves a report. In the example below, the check rejects an ADR with a missing rollback plan and placeholder acceptance criteria before calling a model. The failed check is the expected result.

> **For architects, staff engineers and platform owners:** [A-SDLC Platform Architecture & Research Overview](docs/asdlc-platform-overview.md) — where the demonstrated ADR preflight fits, which capabilities may be reusable across AI advisors, and what remains to be validated.

[See the example PR](https://github.com/edh-project/edh-adr-preflight/pull/1) · [See the check result](https://github.com/edh-project/edh-adr-preflight/actions/runs/45569140916)

In a [local synthetic matched-pair run](docs/evidence/adr-live-matched-pair.md), Qwen and Gemma found the same conflict after both ADRs passed structural checks. The compatible ADR also went to human review because the models raised other findings. Execution authorization is a separate decision. AWS and GCP are proposed delivery targets.

## Engineering Portfolio

**Evidence navigation:** [Model-Agnostic Evidence Discovery Interface (MEDI)](EVIDENCE.md) — public primary sources, version references and evidence boundaries. Experimental documentation, not reviewer instructions.

**EDH — Agentic Software Delivery Research**  
Architecture · Execution Governance · Engineering Evidence · Research Portfolio

| Reviewer navigation | Purpose |
|---|---|
| **[Engineering Portfolio](https://github.com/edh-project/edh-adr-preflight/wiki/Home)** | Executive overview and demonstrated engineering capabilities |
| [Engineering Evidence & Development Roadmap](https://github.com/edh-project/edh-adr-preflight/wiki/Engineering-Evidence-and-Development-Roadmap) | Acceptance evidence, case studies and next engineering steps |
| [Research Directions R01–R09](https://github.com/edh-project/edh-adr-preflight/wiki/A-SDLC-Research-Portfolio) | Nine registered research directions with explicit readiness status |
| [R10 — Cost-Efficient Architectural Governance in Agentic SDLC](docs/research/r10/README.md) | Candidate research proposal: small models, structured context, inference cascades and enterprise economics |
| [R10 BYOI evidence index](docs/evidence/r10-byoi-index.md) | Versioned experimental sources, observations and verification limits |
| [Technical Review & Acceptance Case](https://github.com/edh-project/edh-adr-preflight/wiki/Technical-Review-and-Acceptance-Case) | Proposed end-to-end scenario, feedback questions and acceptance gates |
| [Technical Discussion & Feedback](https://github.com/edh-project/edh-adr-preflight/discussions/3) | Pinned discussion for architecture, reuse and acceptance criteria |

### Public research engagement

[![Project engagement — published weekly totals](https://raw.githubusercontent.com/edh-project/edh-adr-preflight/refs/heads/docs/analytics-methodology/docs/engagement/engagement-overview.svg?v=aggregate4)](https://github.com/edh-project/edh-adr-preflight/tree/docs/analytics-methodology/docs/engagement)

[Full public engagement report](https://github.com/edh-project/edh-adr-preflight/tree/docs/analytics-methodology/docs/engagement) · [Legacy weekly bands](https://github.com/edh-project/edh-adr-preflight/blob/docs/analytics-methodology/docs/engagement/public-metrics.json) · [Exact weekly totals](https://github.com/edh-project/edh-adr-preflight/blob/docs/analytics-methodology/docs/engagement/aggregate-metrics.json) · [Research portal](https://edh-research-engagement-v1.daniel-7cf.workers.dev/)

The report uses privacy-aware, immutable weekly repository totals and legacy traffic bands. Not reported does not mean zero. Clone and view counts do not establish human identity or external endorsement. Portal event-level data is not published. Report refresh and numerical release cadence are separate.

### What is implemented versus proposed

| Capability | Readiness / evidence |
|---|---|
| Deterministic ADR preflight | Implemented; [fixture CI passed](https://github.com/edh-project/edh-adr-preflight/actions/runs/45622863474) |
| Model-assisted review (BYOI) | Configurable adapter implemented. [Local matched-pair evidence](docs/evidence/adr-live-matched-pair.md) |
| Governed MCP execution (R08) | [Standalone synthetic PoC](https://github.com/edh-project/edh-mcp); [13-test acceptance CI passed](https://github.com/edh-project/edh-mcp/actions/runs/45615956732) |
| Execution specification | Human-authored draft example; general contract generation and integrated handoff pending |
| Cross-component verification and evidence | Proposed end-to-end acceptance case; component evidence is not an integrated acceptance result |
| Enterprise IDP / AWS / GCP delivery | Proposed integration architecture; organizational discovery and approval required |

Reviewer feedback is most useful on the actual engineering objective, existing capabilities to reuse, authority boundaries, representative workloads and measurable acceptance criteria. The next step is to agree a bounded, reproducible case before committing to integration. No production deployment or organization-wide adoption is implied.

### Evidence development: branches and historical snapshots

Two independent, open draft changesets extend the common [pre-navigation baseline](https://github.com/edh-project/edh-adr-preflight/tree/94ce5e4a8529956fba7ffc91f9f1db190827930d). Neither candidate is merged; the links distinguish evolving branches from fixed Git revisions.

- **Evidence accessibility (MEDI)** — experimental navigation and pinned-source integrity. [PR #12](https://github.com/edh-project/edh-adr-preflight/pull/12) · Current branch: <https://github.com/edh-project/edh-adr-preflight/tree/research/evidence-discoverability-pilot>
- **Reproducible engineering evidence** — archived original CI reports and bounded hardening proposals. [PR #13](https://github.com/edh-project/edh-adr-preflight/pull/13) · Current branch: <https://github.com/edh-project/edh-adr-preflight/tree/docs/engineering-evidence-snapshot>

**Fixed revision history (2026-11-29 to 2026-12-01):**

- MEDI: [initial index](https://github.com/edh-project/edh-adr-preflight/tree/70a0d5d0b9b01023076039aedef4171a585e161b) → [human-readable interface](https://github.com/edh-project/edh-adr-preflight/tree/48a25849f781712cb9a7a43d2474e8e2b8da72dc) → [manifest](https://github.com/edh-project/edh-adr-preflight/tree/657f232ee929fc8462bcd6de6dae2e1b40d0fa72) → [review protocol](https://github.com/edh-project/edh-adr-preflight/tree/a8a6aaa890301222032f0d80021e736810f84fab) → [pre-remediation](https://github.com/edh-project/edh-adr-preflight/tree/253ce21f4226ea4999dd12f59a120659de2a686c) → [integrity and visible URLs](https://github.com/edh-project/edh-adr-preflight/tree/6ff5a14224b593d7c4744086598a31fbb3998014). [Full change comparison](https://github.com/edh-project/edh-adr-preflight/compare/94ce5e4a8529956fba7ffc91f9f1db190827930d...6ff5a14224b593d7c4744086598a31fbb3998014).
- Engineering evidence: [common baseline](https://github.com/edh-project/edh-adr-preflight/tree/94ce5e4a8529956fba7ffc91f9f1db190827930d) → [original CI evidence snapshot](https://github.com/edh-project/edh-adr-preflight/tree/cddfe9db9cbd40a7434955565d6610220cd56079). [Full change comparison](https://github.com/edh-project/edh-adr-preflight/compare/94ce5e4a8529956fba7ffc91f9f1db190827930d...cddfe9db9cbd40a7434955565d6610220cd56079).

Direct evidence entry points at the fixed candidate revisions: <https://github.com/edh-project/edh-adr-preflight/blob/6ff5a14224b593d7c4744086598a31fbb3998014/EVIDENCE.md> and <https://github.com/edh-project/edh-adr-preflight/blob/cddfe9db9cbd40a7434955565d6610220cd56079/docs/evidence/engineering-snapshot.md>.

These are historical Git snapshots and navigation aids, not equivalent live infrastructure snapshots or proof of improved audit outcomes. Proposed engineering work remains subject to separate acceptance.

## Feedback & Contact

- [Technical review and architecture discussion](https://github.com/edh-project/edh-adr-preflight/discussions/3) — feedback, research priorities and acceptance criteria.
- [Report a reproducible technical finding](https://github.com/edh-project/edh-adr-preflight/issues/new/choose) — defects, test results and documentation corrections.
- [Technical Review & Acceptance Case](https://github.com/edh-project/edh-adr-preflight/wiki/Technical-Review-and-Acceptance-Case) — current readiness, review questions and proposed evidence gates.

### Restricted research documentation — access on request

A separate private research archive contains detailed methodology, experimental history, architectural decision records, evidence provenance, engineering artifacts and documented limitations.

**For a deeper technical review, please contact the author directly to request access to the private repository.** Access is granted individually, subject to the intended review and disclosure scope. If you already have a direct contact or introduction, please use that channel.

Discussions and issues are public. Do not post confidential information or sensitive details in them.

## Architecture

![ADR preflight architecture and future execution boundary](docs/assets/adr-preflight-architecture.svg)

*Visual overview. Solid paths represent the preflight reference; dashed paths represent proposed future integration. The Mermaid source below is also retained as a [versioned file](docs/assets/adr-preflight-architecture.mmd).*

```mermaid
flowchart TD
  PR[GitHub PR: ADR change] --> CI[ADR preflight]
  CI --> L[Deterministic lint]
  L -->|Invalid| X[REJECT]
  L -->|Valid| M[Local model router]
  M --> Q[Qwen 27B primary]
  M --> G[Gemma 31B conditional]
  Q --> R[Structured review]
  G --> R
  R --> P[Deterministic policy]
  P --> A[ALLOW: preflight only]
  P --> H[REVIEW]
  A --> C[Draft contract]
  C -.-> B[Human approval and coding agents: future]
  B -.-> D[CI/CD to AWS or GCP: future]
```

See [detailed architecture and routing](docs/architecture.md). PRs run fixture regression and a separate trusted-base structural check of changed proposed ADRs; valid proposals remain REVIEW pending semantic review. Real model inference is available through the local CLI and the manually dispatched BYOI (Bring Your Own Inference) workflow. A separate private-only runner template is documentation only. The initial matched-pair evaluation uses synthetic inputs.

## Quick demo (Python 3.10+, no packages)

```sh
python3 -m unittest discover -s tests -v
python3 preflight.py --mode fixture --case clean --output reports/clean.json
python3 preflight.py --mode fixture --case conflict --output reports/conflict.json
python3 preflight.py --mode fixture --case incomplete --output reports/incomplete.json
```

The last two commands intentionally return 2 and 3. Fixture mode uses deterministic canned findings, not inference. The accepted baseline ADR-0001 prohibits production credentials in coding agents. ADR-0002 is compatible; ADR-0003 contradicts it; ADR-0004 is incomplete. Reports include source and policy hashes, reviewer status, evidence quotes and timing. The example draft contract is human-authored for ADR-0002 and bound to the source hashes in the report; this is not yet a general-purpose contract compiler.

## Live local inference

The [local runner guide](docs/local-inference.md) shows how to start Qwen and Gemma on loopback and record an evidence manifest.

Run these from the repo directory on the Mac, with the llama.cpp servers already available. Discover exact served model IDs before using them:

```sh
curl -fsS http://127.0.0.1:8080/v1/models
curl -fsS http://127.0.0.1:8081/v1/models
```

```sh
export ADR_PRIMARY_URL=http://127.0.0.1:8080/v1
export ADR_PRIMARY_MODEL='REPLACE_WITH_ACTUAL_QWEN_ALIAS'
export ADR_INDEPENDENT_URL=http://127.0.0.1:8081/v1
export ADR_INDEPENDENT_MODEL='REPLACE_WITH_ACTUAL_GEMMA_ALIAS'
python3 preflight.py --mode live --case clean --output reports/live-clean.json
python3 preflight.py --mode live --case conflict --output reports/live-conflict.json
```

Optional lightweight triage: configure `ADR_TRIAGE_URL` and `ADR_TRIAGE_MODEL` for a separate loopback server (e.g. Qwen 4B, not included). Optional auth is supported through `ADR_PRIMARY_API_KEY`, `ADR_INDEPENDENT_API_KEY`, `ADR_TRIAGE_API_KEY` in the local environment; do not commit keys. The local default permits only loopback HTTP API bases ending in /v1; set ADR_ENDPOINT_POLICY=https-only for trusted HTTPS endpoints. Addresses and ports are configurable. Proxies and redirects are disabled. No paid fallback. Use the exact model IDs reported by your installed llama-server. JSON schema support depends on server build/chat template; malformed or truncated outputs fail closed into REVIEW.

## Bring Your Own Inference (GitHub Actions)

The [semantic validation action](.github/workflows/adr-semantic.yml) runs manually on GitHub-hosted Ubuntu, only on main. Fork or clone this repository into an account where you have write access; enable Actions if needed. Use only synthetic ADRs and dedicated, low-privilege inference credentials because reports in public repositories are public.

Configure **Settings → Secrets and variables → Actions → Variables**:

| Variable | Example (replace with your own reachable service) |
|---|---|
| ADR_PRIMARY_URL | https://inference.example.org:8443/v1 |
| ADR_PRIMARY_MODEL | your-primary-model-id |
| ADR_INDEPENDENT_URL | https://review.example.org:9443/v1 |
| ADR_INDEPENDENT_MODEL | your-independent-model-id |
| ADR_TRIAGE_URL | optional HTTPS API base |
| ADR_TRIAGE_MODEL | optional triage model ID |

URLs include the scheme, hostname, optional custom port and API base ending in /v1. Hosted runners require HTTPS with a valid certificate and a reachable endpoint. localhost on GitHub is not your workstation. Do not expose a personal workstation to the internet just to run this demo.

If authentication is needed, set repository **Secrets** ADR_PRIMARY_API_KEY, ADR_INDEPENDENT_API_KEY and optionally ADR_TRIAGE_API_KEY. Never put keys in URLs, variables or dispatch inputs. Configure trusted endpoint URLs in repository Variables, not in PRs or model responses. Use dedicated disposable credentials; an inference provider receives its own token and the synthetic documents.

Open **Actions → ADR preflight - semantic validation (BYOI) → Run workflow**. Select a synthetic case and optionally override model IDs. Choose adaptive or always_independent routing and a per-request timeout (1–300 seconds). Empty overrides use repository Variables. Missing required model configuration or provider errors result in REVIEW; invalid ADRs return REJECT before contacting providers. REVIEW and REJECT produce nonzero exit codes intentionally; the summary and JSON report are still uploaded.

For a private-network endpoint use the local CLI or a separately isolated private execution environment. Never attach a self-hosted runner to this public repository. No third-party model has been tested for compatibility yet; the adapter expects the structured-output contract used by the current llama.cpp client.

## Routing and policy

1. Lint proposed ADR and accepted baseline. Any structural failure => REJECT (3) without inference.
2. Optional lightweight triage; primary reasoning is always required.
3. Independent review on high risk, any finding or reviewer failure; always_independent also invokes it for a clean low-risk ADR.
4. Any finding, reviewer failure or high-risk classification => REVIEW (2). No findings on low-risk valid input => ALLOW (0), meaning preflight pass only. Human approval is mandatory before any actual execution; the PoC never dispatches agents, changes cloud resources or grants credentials. A model may miss a conflict or invent a plausible interpretation; exact quotation verification is not semantic truth verification. Risk labels are untrusted human inputs in this demo; production risk classification must be enforced independently.

## GitHub Actions

The [developer evidence workflow](.github/workflows/adr-local-evidence.yml) verifies the policy and ADR source hashes in a manifest submitted after a local run. A [verified Actions run](https://github.com/edh-project/edh-adr-preflight/actions/runs/45771815066) published the checked manifest and its summary. Model and runtime details come from the developer's machine.

`adr-fixtures.yml` runs unit tests and all three synthetic cases on GitHub-hosted runners. Its success proves fixture behavior only. 

[Private-only runner template](docs/examples/adr-live.private.yml) is deliberately outside `.github/workflows`. Do not enable it in a public repository or attach a daily-use Mac as a self-hosted runner. Run live examples via the local CLI on a trusted machine or use the hosted BYOI workflow with operator-configured HTTPS endpoints. No private infrastructure or production credentials are needed. Public CI must use GitHub-hosted runners; any future private inference integration requires a separately isolated execution boundary. The PR structural workflow reads ADRs against the base revision; it is a demo check, not an immutable security boundary. Protect workflow definitions before relying on it for enforcement.

## Validation status

The [initial fixture CI run](https://github.com/edh-project/edh-adr-preflight/actions/runs/45484648754) completed successfully. Seven unit tests and three synthetic scenarios passed. This is evidence of deterministic fixture behavior, not live inference accuracy. The initial Qwen/Gemma evaluation covers synthetic inputs. Integrated agent execution and cloud delivery remain proposed.

## Integration roadmap (not implemented)

- Connect changed-ADR PR structural reports to a bounded semantic review executor; support arbitrary ADR inputs in live inference.
- Real acceptance dataset, repeated live runs, false-accept / false-reject metrics and cost/latency comparisons across models.
- Canonical policy and execution contract schemas, signed human approvals, replay protection and EDH admission integration.
- Reusable GitHub workflow and integration with IDP / AWS/GCP delivery pipelines.

References: [llama.cpp server API](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md), [GitHub Actions security](https://docs.github.com/en/actions/reference/security/secure-use).
