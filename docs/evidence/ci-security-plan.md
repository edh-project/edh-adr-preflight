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

## P0.1 verified evidence (2026-12-01)

Run [46597114248](https://github.com/edh-project/edh-adr-preflight/actions/runs/46597114248), artifact 15462400800: ZIP digest `f7eb0d4069064655a5f23ae550d9d565d28e244363e7e83126699db4e9da33fc` matched the API, CRC passed, all four members inspected. The report records checkout revision `0d3ae6e89b184024a34f0db8ec2d92d3556714df` (PR merge checkout, not the head SHA). Six active workflows, seven zizmor inputs including the template; zero zizmor findings, both negative controls detected, tracked-tree secret scan passed. All downloads used the original route; fallback untested.

## P0.2 Python SAST

Use Bandit 1.9.4 in an isolated CPython 3.12 environment with all seven wheel hashes pinned in `security/requirements.txt`. Hashes were checked against versioned [PyPI release metadata](https://pypi.org/project/bandit/1.9.4/) and corresponding dependencies' release pages. No source builds or floating dependencies. The job scans all tracked Python files, including tests and experimental scripts, without executing them. No rules skipped; ignore inline nosec directives. Publish sanitized file/line/rule/severity/confidence metadata, version/lock identity and scan results. HIGH findings and scanner errors block the check; LOW/MEDIUM are explicitly recorded and require triage before P0 acceptance. A synthetic unsafe subprocess invocation must trigger B602 HIGH and a nonzero scanner exit. It is never executed.

This is static analysis, not proof of absence of vulnerabilities. Repository rulesets read returned an empty list; branch-protection API read returned HTTP 403 for the integration. No required-check enforcement or Dependabot activation is asserted; no repository settings changed. Keep the draft open.
