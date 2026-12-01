# ADR-EVOLUTION-001: From Ambiguous Requirements to Evidence-Governed Agentic Execution

**Recorded:** 2026-12-01  
**Status:** Proposed — retrospective architectural decision record  
**Scope:** EDH ADR Preflight, evidence governance and execution isolation  
**Related:** [PR #12 — MEDI](https://github.com/edh-project/edh-adr-preflight/pull/12), [PR #13 — Engineering Evidence](https://github.com/edh-project/edh-adr-preflight/pull/13), EDH-PLATFORM-01  
**Relationship to existing ADRs:** complements [ADR-0001: Agent execution boundaries](https://github.com/edh-project/edh-adr-preflight/blob/94ce5e4a8529956fba7ffc91f9f1db190827930d/adr/accepted/ADR-0001.md); does not supersede it or form part of the synthetic test corpus.

## 1. Context and requirement discovery

EDH's earlier capability governance and human approval work predated the public ADR Preflight reference. A brief informal discussion with a platform engineering stakeholder prompted a narrower public engineering investigation. No formal product requirements, internal architecture specification or enterprise acceptance criteria were supplied to this work.

The author formulated a hypothesis: an Internal Developer Platform supporting agentic software delivery may benefit from architectural decision validation before implementation, explicit execution authorization, bounded infrastructure access, independently inspectable evidence, and integration with existing delivery platforms rather than replacing them.

These are author-derived engineering hypotheses, not employer requirements or an approved internal design. The public reference uses synthetic inputs and does not expose private EDH infrastructure. The chronology below is a retrospective synthesis, not contemporaneously approved ADRs or an exhaustive commit history.

## 2. Decision evolution

![Architectural decision evolution](../assets/architectural-decision-evolution.svg)

| Period | Observation or engineering result | Architectural response |
| --- | --- | --- |
| Before November 24 | Earlier EDH capability governance and remote approval mechanisms (project history, not independently attested here) | Reuse governance principles without depending on the private runtime. |
| November 24–25 | Incomplete stakeholder requirements; public review desired | Build a narrow ADR Preflight reference instead of an entire IDP. |
| November 25–26 | Architectural validity and execution authorization are distinct | Deterministic checks, trusted-base policy, separate approval boundary. |
| November 26–27 | Local 4B/27B/31B investigations exposed structured-output and semantic limitations | Treat inference as advisory; validate output, route uncertainty to human review, retain negative results. |
| November 27–28 | Hosted and local inference have different connectivity, credential and operational constraints | Configurable BYOI with explicit endpoint and credential boundaries; no assumption that every provider path works. |
| November 28–30 | Workstation availability concerns and inconsistent external evidence retrieval | Reassess execution-host trust and preserve historical evidence; distinguish observations from explanations. |
| December 1 | Technical feedback exposed gaps in verifiable container, orchestration and IaC delivery | Consolidate evidence; start a bounded ephemeral secure execution platform. |

### Evidence that changed the decisions

- The original deterministic fixture run records ALLOW, REVIEW and REJECT with exits 0, 2 and 3. ALLOW does not authorize execution. The original changed-ADR structural check rejected missing rollback and an unresolved placeholder before inference. See [original reports and provenance](https://github.com/edh-project/edh-adr-preflight/blob/cddfe9db9cbd40a7434955565d6610220cd56079/docs/evidence/engineering-snapshot.md).
- Local matched-pair evidence is an author-reported experiment: both valid inputs ended in REVIEW, despite different conflict findings. The small-model experiments do not establish general semantic accuracy. See [local matched-pair](https://github.com/edh-project/edh-adr-preflight/blob/94ce5e4a8529956fba7ffc91f9f1db190827930d/docs/evidence/adr-live-matched-pair.md) and [R10 first hosted evidence](https://github.com/edh-project/edh-adr-preflight/blob/94ce5e4a8529956fba7ffc91f9f1db190827930d/docs/research/r10/evidence/first-hosted/evidence.json). Hosted results are minimized derivatives, not original raw responses.
- External evidence discovery varied across retrieval environments. MEDI is a documentation experiment, not demonstrated universal retrieval reliability or evidence of review effectiveness. See [pinned MEDI candidate](https://github.com/edh-project/edh-adr-preflight/blob/6ff5a14224b593d7c4744086598a31fbb3998014/EVIDENCE.md). Historical observations are not retrospectively overwritten.
- The original engineering evidence snapshot preserves four exact original CI report members; integrity checks establish byte identity, not the truth of every conclusion.
- P0.1 pinned existing workflow references, added Dependabot configuration and workflow/secret scanning. [First security run](https://github.com/edh-project/edh-adr-preflight/actions/runs/46593802942) failed before scanning with curl HTTP 618. [Recovery revision](https://github.com/edh-project/edh-adr-preflight/commit/f2e736bbd7aaccd4fa5e028051d63afb0df803ee) added a checksum-bound official release-asset fallback. [Repeat security run](https://github.com/edh-project/edh-adr-preflight/actions/runs/46594068329) logged PASS for actionlint, zizmor, unsafe workflow rejection, Gitleaks and synthetic secret rejection; [fixture CI](https://github.com/edh-project/edh-adr-preflight/actions/runs/46594068376) also passed. All three tools downloaded through their original route on the repeat: the fallback was not exercised and causality is not established. Python source SAST, activation of Dependabot and repository-level enforcement remain open. See [P0.1 scope](https://github.com/edh-project/edh-adr-preflight/blob/f2e736bbd7aaccd4fa5e028051d63afb0df803ee/docs/evidence/ci-security-plan.md).

## 3. Decision

Adopt layered architecture. No model, coding agent, retrieval mechanism or individual development workstation is the sole authority for architectural correctness or infrastructure execution.

Distinguish deterministic architectural validation, model-assisted semantic assessment, independent authorization, isolated workload execution, and independently inspectable evidence. A successful preflight decision does not authorize infrastructure changes. Uncertain model results fail closed to human review; model agreement is not proof.

## 4. Execution environment and trust boundaries

The personal development workstation may remain an inference provider for explicitly bounded experiments when its integrity and availability are suitable. It is not the default execution environment for untrusted coding agents.

The immediate target is an ephemeral GitHub-hosted Linux integration environment: Docker, kind and Terraform-managed Kubernetes resources. Cluster bootstrap is separate from Terraform resource management. Use only synthetic workloads, no private endpoints, production credentials, paid runners or separately provisioned cloud resources. GitHub-hosted compute is still cloud infrastructure. This is an integration test, not a hardened multi-tenant sandbox for arbitrary adversarial agents.

A future dedicated Linux execution plane using KVM-based Firecracker microVMs will be evaluated separately. It is not part of the current implementation or its acceptance gate.

![Proposed dedicated Linux execution plane](../assets/future-isolated-agent-execution.svg)

A hardened host, patched host/guest kernels and microcode, Jailer or equivalent constraints, restrictive seccomp, resource limits, tightly controlled credentials and egress, disposable workloads and verified isolation tests are necessary design considerations. Firecracker does not replace admission policy or authorization. See the [pinned upstream production host recommendations](https://github.com/firecracker-microvm/firecracker/blob/3478dd544fcbbd55a535e573049fbfadb797b04d/docs/prod-host-setup.md).

## 5. Alternatives considered

| Alternative | Decision and rationale |
| --- | --- |
| Run all agent workloads on a daily-use workstation | Reject as default: mixes operator data, identities and experimental code; increases availability coupling. |
| Give agents shared deployment credentials | Reject: undermines accountability and least privilege. |
| Treat LLM agreement as execution authorization | Reject: correlated errors and untrusted output. |
| Depend on one external AI provider | Reject as architectural dependency: retain interchangeable bounded inference. |
| Provision enterprise cloud infrastructure immediately | Defer: no confirmed enterprise workload or authority to deploy. |
| Ephemeral Kubernetes integration infrastructure | Select for current increment: reproducible workload, policy and IaC tests with bounded scope. |
| Dedicated Firecracker execution plane | Proposed: evaluate stronger workload isolation against explicit threat model and acceptance criteria. |

## 6. Security and operational assumptions

Unexpected service behavior or availability failures can justify precautionary trust-boundary changes. They do not establish compromise, malicious activity, attribution or causality without independently validated evidence. Changing the network connection alone does not establish endpoint integrity. Architectural controls are justified by the threat model irrespective of any individual incident.

Personal incident details and unverified hypotheses are excluded from this public record. No employer, stakeholder or third party is implicated by the architectural decisions.

## 7. Current implementation: EDH-PLATFORM-01

See [PR #13](https://github.com/edh-project/edh-adr-preflight/pull/13) for the work package and [proposed architecture](https://github.com/edh-project/edh-adr-preflight/blob/e6de895b3cf76f150892d81a88b1b3eaeeb25242/docs/assets/ephemeral-secure-execution-platform.svg).

| Work package | Preliminary estimated engineering effort |
| --- | ---: |
| CI supply-chain hardening | 2–4 h |
| Docker and ephemeral Kubernetes | 3–5 h |
| Terraform and isolation policies | 3–6 h |
| Negative tests and engineering evidence | 2–4 h |
| **Total** | **10–19 h** |

These are estimates, not measured actuals, deadlines or guarantees. P0.1 checks have run; remaining P0 and all P1 acceptance are pending.

## 8. Acceptance criteria

- Pin workflow dependencies; reject deliberately unsafe workflows and synthetic secrets; record scanner findings, limitations and exceptions.
- Preserve existing ADR fixture exits 0/2/3 and execution_authorized=false.
- Demonstrate non-root workload execution; record image identity, SBOM and scan results.
- Verify Terraform plan/apply/destroy and cleanup; record actual job and container outcomes.
- Verify denied unauthorized secret reads and deployment creation, and rejection of privileged pods. Claim network denial only after compatible network policy enforcement is tested.
- Preserve sanitized evidence with tested revision, tool versions, outcomes and limitations; retain failures rather than replacing them with later successes.
- Evaluate a separate hardened execution plane only when its threat model, isolation requirements and resources are agreed. No Firecracker acceptance claimed by this increment.

## 9. Consequences

Additional validation, isolation and evidence management increase complexity. In exchange, the architecture reduces coupling to individual workstations, undocumented runtime state, model behavior and unverifiable claims. Review and approval must remain distinct from implementation.

The integration platform can demonstrate synthetic-workload feasibility only; it does not establish production readiness, enterprise adoption, organizational impact or measured economic savings.

## 10. Rollback

Disable experimental execution workflows, revoke associated credentials if applicable, destroy disposable infrastructure and restore the last accepted configuration through a new versioned change. Preserve original reports, failure records and historical revisions. Do not rewrite history.

## 11. Historical navigation

- [Common pre-navigation baseline](https://github.com/edh-project/edh-adr-preflight/tree/94ce5e4a8529956fba7ffc91f9f1db190827930d)
- [Historical navigation in main](https://github.com/edh-project/edh-adr-preflight/blob/cccc245147798f50f5a3418d1bda15d5838e22ee/README.md#evidence-development-branches-and-historical-snapshots)
- [MEDI candidate](https://github.com/edh-project/edh-adr-preflight/tree/6ff5a14224b593d7c4744086598a31fbb3998014)
- [Original engineering evidence](https://github.com/edh-project/edh-adr-preflight/tree/cddfe9db9cbd40a7434955565d6610220cd56079)
- [P0.1 recovery](https://github.com/edh-project/edh-adr-preflight/tree/f2e736bbd7aaccd4fa5e028051d63afb0df803ee)

**Architectural principle:** Intelligence is not authority. Isolation is not trust. Evidence is not authorization.

## Subsequent decision — continuous security revalidation (2026-12-01)

[ADR-SECURITY-001](ADR-SECURITY-001.md) extends this record with a continuous P0 security workstream, revision-bound acceptance, explicit remediation and revalidation triggers, and separate development versus final acceptance gates. The original retrospective record remains available at [1a7a537](https://github.com/edh-project/edh-adr-preflight/blob/1a7a537ee46d59349785d99176def5e9b26a3784/docs/decisions/ADR-EVOLUTION-001.md).
