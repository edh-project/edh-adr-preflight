# EDH-PLATFORM-01 / P0.1 — CI supply-chain controls

This candidate starts P0. Existing workflow semantics and trusted-base ADR checks are unchanged; action references alone are replaced with full commit SHA pins. The private demo template is pinned but remains outside the active workflow directory. Dependabot configuration requests weekly GitHub Actions updates; actual activation is not asserted.

## Provenance

Pins were resolved from the upstream v4 tag refs and commit objects on 2026-12-01:
- [actions/checkout](https://github.com/actions/checkout/commit/11d5960a326750d5838078e36cf38b85af677262)
- [actions/upload-artifact](https://github.com/actions/upload-artifact/commit/ea165f8d65b6e75b540449e92b4886f43607fa02)

The runner downloads version-specific Linux x64 releases of [actionlint v1.7.12](https://github.com/rhysd/actionlint/releases/tag/v1.7.12), [zizmor v1.33.1](https://github.com/zizmorcore/zizmor/releases/tag/v1.33.1) and [Gitleaks v8.30.1](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1). Archive SHA-256 digests were obtained from GitHub release metadata; the script verifies bytes before extracting only the expected executable. No scanner credentials or paid service required.

## Acceptance

- Workflow syntax via actionlint (auxiliary shellcheck and pyflakes disabled).
- Offline zizmor audit, including the private template; informational and low findings recorded, medium/high findings or scanner errors fail CI.
- Unsafe synthetic workflow outside the active workflow directory must trigger both unpinned-uses and template-injection findings.
- Gitleaks scans the tracked tree only; a generated nonfunctional token-shaped control must trigger detection. Raw secret matches are not published.
- CI artifact contains tool release identities, pinned archive digests, exit codes, workflow audit findings and a machine-readable summary.

The PR check executes candidate code on a read-only ephemeral runner. It does not establish an immutable enforcement boundary; required checks and protected workflow changes must be configured separately. Offline audits do not validate upstream action ownership or advisories, and the scan is not a git-history audit. Python source SAST and triage of actual findings remain P0 follow-up work. No claims of passing these checks until a real CI run is inspected. No new inference runs or production infrastructure.

## First execution and bounded recovery

[Run 46593802942](https://github.com/edh-project/edh-adr-preflight/actions/runs/46593802942) failed before scanning: curl reported HTTP 618, followed by CalledProcessError. Its evidence artifact was uploaded successfully. No root cause is established. A subsequent increment adds the official public release-asset API as a fallback only after a transport failure, retaining the same SHA-256 checks and reporting per-tool download attempts. An integrity mismatch remains fatal. No scanner or negative control is bypassed.
