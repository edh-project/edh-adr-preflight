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

## Revalidation observation and bounded base-image alternative

[Run 46603913325](https://github.com/edh-project/edh-adr-preflight/actions/runs/46603913325) built the Debian Bookworm image and produced an SBOM, but Trivy blocked it before Docker fixture execution or kind bootstrap. The original [summary](../evidence/ci/46603913325/platform-summary.json) records 100 HIGH and 2 CRITICAL package/CVE records (32 distinct CVE identifiers across those severities), 160 MEDIUM, 119 LOW and 11 UNKNOWN. Of the 102 blocking records, 96 had no fixed version listed in that report. These are scanner observations, not confirmed exploitability. The database was updated at 07:10:20 UTC on December 1. Image size 123685013 bytes; 107 SBOM components; observed script duration 22.632 seconds. Cleanup was not required because no cluster was created.

Original [artifact 15465201508](https://github.com/edh-project/edh-adr-preflight/actions/runs/46603913325/artifacts/15465201508): archive SHA-256 `2ab9cc32b914239c2529f2230a552ab3482ddc27fd1da2951b8ba577c830ba08`; downloaded and CRC verified. Original summary member SHA-256 `87e3bd00ae13a112004ee95d955e82bbf00dcc1227b8cf83914b6305aefa29b8`. SBOM member SHA-256 `0077179380208fa0ae304d1ce3b0046e3aff743615b17b791ed6d32f22421539`; vulnerability report member SHA-256 `9190494f5b59b11545625968d8f9ce28a5041ddc21b9683c754ce8741bfd8136`. The latter two original members remain in the retention-limited CI artifact. Security CI and fixture CI passed on that revision; finding deltas require separate review.

**Decision increment:** try a single smaller official Python 3.12 Alpine 3.24 base, with fixed index digest verified against [Docker Hub layer metadata](https://hub.docker.com/layers/library/python/3.12-alpine3.24/images/sha256-a3ac3aabca1f7807d610421857539031b8e03e9ce9c7ff57576528ac07d0f970). Fewer base OS packages may reduce inherited exposure; musl compatibility and actual scan results must be tested. This is not a claim of zero vulnerabilities or a guaranteed fix. Keep the original image history, same scanner version, full severity reporting and unchanged HIGH/CRITICAL blocking policy. No ignore-unfixed, exception, allowlist or suppression. If the alternative also fails, triage and decide the next bounded remediation rather than iterating indefinitely.

### Alpine alternative observation and targeted remediation

[Run 46604305032](https://github.com/edh-project/edh-adr-preflight/actions/runs/46604305032) built the Alpine image but again stopped before execution: 16 HIGH, zero CRITICAL, 17 MEDIUM, 5 LOW; 40 SBOM components; image size 48940434 bytes; elapsed 14.905 seconds. The same vulnerability database update timestamp was reported. All 16 blocking records are distinct CVE IDs for krb5-libs 1.22.2-r1, with fixed version 1.22.3-r0 listed in each record. The old Bookworm and Alpine results are independent revision-bound observations, not proof of future vulnerability status.

Artifact [15463824672](https://github.com/edh-project/edh-adr-preflight/actions/runs/46604305032/artifacts/15463824672) ZIP SHA-256 `df37d7999c10ac11a335f4854a9cfbd170ea65e54d8265d483bc25973487526f`; verified digest and ZIP CRC. [Original summary](../evidence/ci/46604305032/platform-summary.json) member SHA-256 `4b242e2403ae62fd032534d42d3322e37981565d2f01b62edb55ef145f4693fe`; SBOM SHA-256 `8e5db7dbc49e0b5bda855f22db156776bee39589a24bd715c3d2fecd0c8137e7`; vulnerability report SHA-256 `6538d166cd3ccce7fa7568058ed8f722e34c8334a282f6cbe7cf720e5dad5859`. Full SBOM and scan remain in the retention-limited CI artifact.

**Decision increment:** install exactly krb5-libs 1.22.3-r0 from the signed Alpine v3.24 main repository; the [official x86_64 package index](https://pkgs.alpinelinux.org/packages?branch=v3.24&name=krb5-libs&arch=x86_64) lists that version. This requires network access during the image build only, rather than the previous network-none build. The base index digest remains fixed. APK verifies signed packages using base-image trust roots; the repository and transitive package availability are mutable, so the build is not claimed bit-reproducible. The final image and SBOM must attest the exact package version; the full vulnerability gate remains unchanged. No runtime network expansion, secret mounts, production identity, scanner exclusions or risk exception.

P0 revalidation: [Security CI 46604305026](https://github.com/edh-project/edh-adr-preflight/actions/runs/46604305026) and [Fixture CI 46604305139](https://github.com/edh-project/edh-adr-preflight/actions/runs/46604305139) passed. SAST artifact 15465391457 ZIP SHA-256 `682ca08d1d9ad9b062fd2dc401f101a9597aa9d12318e153ca7dcff20d48b349` verified with CRC; 13 Python files, 36 LOW, zero MEDIUM/HIGH. Against P0.4 the finding multiset grouped by file, rule, severity and confidence added B404 once and B603 twice in platform_fixtures.py; all previous grouped findings are unchanged. The new calls use shell-free argument arrays in the bounded hosted-runner orchestration, with no user-supplied command text or ambient kubeconfig. Executable provenance and runner PATH remain assumptions to review. This is initial triage, not a waiver; no findings suppressed.
