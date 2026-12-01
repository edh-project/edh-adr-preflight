# ADR-PLATFORM-001: Fixture-only container and ephemeral Kubernetes integration

**Recorded:** 2026-12-01  
**Status:** Proposed — P1.1 candidate, runtime acceptance pending  
**Related:** [ADR-EVOLUTION-001](ADR-EVOLUTION-001.md), [ADR-SECURITY-001](ADR-SECURITY-001.md), [PR #13](https://github.com/edh-project/edh-adr-preflight/pull/13)

## Context and decision

Demonstrate an actual container delivery and Kubernetes execution lifecycle using the existing deterministic ADR fixtures. Do not containerize the full research environment or grant execution authority. The image includes only the preflight policy, synthetic ADRs, schema and a fixture-only entry point. The entry point refuses a different runtime UID/GID and does not expose live inference as an option.

Run the same three fixtures in Docker and in a single-node kind cluster on a standard disposable GitHub-hosted Linux runner. Use a digest-pinned Python base and kind node image, checksum-verified kind and Trivy releases, non-root workload identity, no mounted service-account token, no capability additions, read-only root filesystem, bounded resources and restricted Pod Security admission. Docker execution uses network none. Kubernetes network isolation is not established by this increment. The kind node itself requires privileged host access, so the runner is disposable and not a multi-tenant agent sandbox.

The namespace, service account and Jobs are applied as explicit Kubernetes API objects for P1.1. P1.2 will replace resource provisioning with Terraform rather than creating a second cluster. This is not yet IaC lifecycle or runtime RBAC acceptance.

## Dependency provenance

- [Python Official Image index](https://hub.docker.com/layers/library/python/3.12-slim-bookworm/images/sha256-fc6e3bfe156223de0bc00de81efe2a92747194ad4e960238a06dafbf33815fe0): selected index digest is fixed in Dockerfile; actual pull/build must succeed.
- [kind v0.33.0](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0): pinned node v1.35.8 from its supported image list and Linux amd64 binary SHA-256 from release metadata.
- [Trivy v0.76.2](https://github.com/aquasecurity/trivy/releases/tag/v0.76.2): Linux x64 archive SHA-256 from release metadata. Same bytes required for either official download route. Vulnerability database is time-dependent; record version/database metadata. No claim that a future scan produces identical findings.
- Docker and Python runner tooling are supplied by the hosted runner; record observed versions/identity. kubectl is invoked inside the pinned node image, never against an ambient cluster.

## Acceptance

- Build image without runtime dependencies from PyPI, record local image config identity (not a registry manifest digest) and size; generate CycloneDX SBOM and vulnerability report. HIGH/CRITICAL findings and scan errors block further integration; lower findings remain visible for triage.
- Assert Docker and Kubernetes report decisions, exact source and policy hashes, non-root runtime identity, and execution_authorized=false. The same fixture reports must match between environments. Expected CLI results: ALLOW/0, REVIEW/2, REJECT/3. Kubernetes Jobs with expected nonzero exits must terminate Failed without retries; that is correct fixture behavior, not an integration failure.
- Load the built image into kind, compare image config identity, record actual Pod image ID, Job condition and exit code; never pull the workload image from a registry.
- Attempt cleanup on all normal failure paths after bootstrap starts; verify the named cluster is absent. Runner disposal remains the fallback for abrupt cancellation. Measure elapsed time against the eight-minute fixture integration target; no guarantee.
- Continue P0 checks on every revision. Triage new findings; no hidden scanner suppression. Terraform lifecycle, authorization negative tests, verified network policy, independent final review and repository-level enforcement remain open.

## Alternatives and rollback

Reject a production cluster, local personal host or general-purpose untrusted agent image for this bounded increment. Defer Terraform management and Firecracker evaluation to their own acceptance gates. If the candidate fails, retain its evidence, correct it in a new commit or revert the increment without rewriting history. No deployment, live inference or cloud account resources are authorized.
