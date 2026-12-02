# ADR-SECURITY-001: Incremental Security Acceptance with Continuous Revalidation

**Recorded:** 2026-12-01  
**Status:** Proposed — working policy for the EDH-PLATFORM-01 draft; formal acceptance pending review and merge  
**Scope:** EDH ADR Preflight delivery pipeline, P0 security controls and subsequent integration increments  
**Related:** [ADR-EVOLUTION-001](ADR-EVOLUTION-001.md), [ADR-0001](https://github.com/edh-project/edh-adr-preflight/blob/94ce5e4a8529956fba7ffc91f9f1db190827930d/adr/accepted/ADR-0001.md), [PR #13](https://github.com/edh-project/edh-adr-preflight/pull/13)  
**Decision owner:** project maintainer. Independent security review is a target governance control, not an existing organizational role.

## Context

P0 has established workflow pinning, syntax and offline security audits, tracked-tree secret scanning and Python static analysis with negative controls. The verified historical run is [46598504430](https://github.com/edh-project/edh-adr-preflight/actions/runs/46598504430), with [original reports and initial triage](https://github.com/edh-project/edh-adr-preflight/blob/2ddc9b30484a01e2234e9832f5c7daa6c438b89a/docs/evidence/ci-security-plan.md). Bandit recorded 33 LOW, zero MEDIUM and zero HIGH findings on 11 tracked Python files; no findings were suppressed. Category-level triage is not risk acceptance. Dependabot activation and repository-level required checks remain unverified; ruleset enumeration was empty and branch-protection read returned HTTP 403.

Each new delivery layer introduces dependencies and trust boundaries that the existing checks cannot fully cover. A one-time security acceptance would therefore become stale. Equally, requiring enterprise administrative controls before any isolated development would unnecessarily block bounded synthetic integration work.

This decision follows public secure development practices, not an assertion about any employer's internal policies or certification against a framework.

## Decision

P0 is a continuous security workstream, not a terminal project phase. Proceed with P1 in the isolated draft while retaining all existing controls, adding risk-relevant checks in the same increment that introduces a new surface, and reopening remediation whenever evidence or the threat model changes. A prior PASS applies only to its tested revision, inputs, tool configuration and scope.

![Continuous security revalidation](../assets/continuous-security-revalidation.svg)

| Increment | Required additional security evidence |
| --- | --- |
| P1.1 — Docker and kind | Base image digest and tool provenance; image vulnerability scan, SBOM, non-root execution and fixture regression; bounded cluster bootstrap. |
| P1.2 — Terraform and isolation | Locked provider dependencies, IaC/configuration validation, plan review, scoped identities and permissions; protect Terraform state and manage credentials securely; record the results of apply, verification and destroy. |
| P1.3 — Runtime authorization | Negative tests for unauthorized secret reads, deployment creation and privileged pod admission; network denial only with a compatible CNI and observed enforcement. |
| Future dedicated execution plane | Separate ADR/threat model and explicit host, hypervisor, guest, egress and resource isolation validation; no claim that kind proves microVM isolation. |

Existing fixture semantics and execution_authorized=false remain invariant. A model, scanner or successful CI run cannot grant execution authority.

## Revalidation triggers and gates

Re-run applicable baseline and increment-specific checks on every candidate PR revision and against the intended merge revision. Revalidate on dependency, base image, scanner/rule, workflow, permission, network, runtime or threat-model changes; review newly disclosed vulnerabilities even if source code is unchanged. Periodic monitoring and scheduled rescanning are proposed follow-ups, not yet implemented.

- **PASS:** all required applicable checks actually executed successfully; negative controls detected; findings reviewed according to the current risk policy; evidence identifies the candidate and tested checkout.
- **REVIEW:** new or changed findings, ambiguous scope, changed scanner coverage or missing independent review; triage before acceptance. LOW findings remain recorded; MEDIUM findings require explicit disposition. Existing LOW findings are not an allowance for new findings.
- **BLOCK:** failed required tests, HIGH/CRITICAL findings under the applicable policy, failed negative controls, missing required evidence, checksum mismatch, scanner error, or unverified enforcement needed for the proposed release. Missing/inapplicable checks must not be represented as PASS.
- **NOT APPLICABLE:** documented scope rationale and approval; no implied validation of the omitted surface.

These are proposed acceptance rules across layers, distinct from the currently implemented scanner exit policies. Automated gates must be introduced incrementally and tested; this ADR does not claim a baseline-delta engine or a release enforcement mechanism already exists.

## Evidence and remediation loop

Maintain immutable references to each original report, scanner/tool and policy version, tested commit or merge checkout, applicable configuration and artifact identity. Compare finding identity (rule, path, normalized location/context where available), severity and coverage against the previous comparable baseline; do not compare raw counts alone. Explicitly record changed tools, rules, scope and known false positives. Keep original findings even after remediation.

For each material finding, record owner, affected surface, evidence, severity/reachability, disposition, proposed fix, and validation criteria. Reopen P0 remediation when an increment introduces a regression, expands the trust boundary or invalidates earlier evidence. Fixes require a repeat test and, where practical, a negative regression test. No silent suppressions, threshold changes or baseline resets to obtain green CI.

Any future risk exception requires a written rationale, bounded scope, compensating controls, accountable human approval, expiry and revalidation. No exception can authorize a prohibited workload or waive a missing mandatory isolation boundary. An author-only decision is not independent approval. No exceptions are granted by this ADR.

## Development versus final acceptance

P1 development may proceed in the draft on standard GitHub-hosted runners using synthetic data and no private inference, production credentials, paid compute or persistent infrastructure. A failed gate must be investigated; it does not authorize deployment, merge or promotion.

Before final integration: verify applicable checks on the actual merge candidate, review residual findings and exceptions, confirm the required-check configuration and protection of workflow/policy changes, and resolve or explicitly document any unavailable administrative verification. Missing mandatory controls block the corresponding acceptance claim. The current 403 and unverified Dependabot activation stay open; this ADR does not change repository settings. Do not treat candidate-controlled workflows as an immutable security boundary.

## Alternatives and consequences

| Alternative | Decision |
| --- | --- |
| Freeze P0 after its first successful run | Reject: new surfaces invalidate coverage assumptions. |
| Defer all security work until P1 is complete | Reject: delays detection and increases remediation cost. |
| Block all isolated development on unavailable enterprise settings | Reject: distinguish bounded development from release authorization. |
| Incremental security acceptance and revalidation | Select: measurable evidence, explicit remediation and bounded progress. |

Additional CI time, finding triage and tool maintenance are accepted costs. Keep the scanner set minimal and complementary; expand only when a new risk warrants it. This policy does not establish production readiness, organizational compliance or independent assurance.

## Acceptance and rollback

Demonstrate the loop through successive P1 changesets: existing gates continue to run, new surfaces have applicable checks, seeded violations fail, results are attributable to exact tested revisions, and regressions return to remediation. Record actual overhead rather than estimate success from the number of scanners.

If a new increment cannot meet its security boundary, disable or revert that increment with a new commit, remove disposable resources, revoke affected credentials if relevant, preserve failed evidence and revalidate the last known-good scope. Do not rewrite historical reports or bypass checks to restore delivery.

## Public references

- [NIST SSDF](https://csrc.nist.gov/Projects/SSDF) and [NCCoE mapping to the DevSecOps reference model](https://pages.nist.gov/nccoe-devsecops/mapping-ssdf.html): PO.4 security-check criteria, PW.7 code analysis, PW.8 executable testing, RV.1 ongoing identification of vulnerabilities and RV.2 remediation.
- [OWASP SAMM — Requirements-driven Testing](https://owaspsamm.org/model/verification/requirements-driven-testing/): recurring automated security regression and control verification.
- [OWASP SAMM — Defect Management](https://owaspsamm.org/model/implementation/defect-management/): record and triage security defects.

**Principle:** security acceptance is revision-bound; security responsibility is continuous.
