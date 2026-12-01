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

## P0.2 observed results and evidence preservation

[Security CI 46598504430](https://github.com/edh-project/edh-adr-preflight/actions/runs/46598504430) and [fixture CI 46598504438](https://github.com/edh-project/edh-adr-preflight/actions/runs/46598504438) completed successfully. Head: `60d8e61e5e6b1f7727c2e566a18ee4de2ca766f9`; actual PR merge checkout: `4973c4b645aadd9eac5e06df030d0699b335a79a`, verified parents main `cccc245147798f50f5a3418d1bda15d5838e22ee` and candidate head. Both downloaded ZIP digests matched GitHub metadata and CRC validation passed.

| Original artifact | ZIP SHA-256 | Archived original summary |
| --- | --- | --- |
| 15462382336 (Python SAST) | `875f91585865b0737e0321c7ddbad2ff9bc22a9f5e3ea498bef73920cdb85dbd` | [python-sast-summary.json](ci/46598504430/python-sast-summary.json) |
| 15462642047 (workflow and secret checks) | `f0b415dc9793b5f0a7afd84e372649654cbaac0a1e241f8b634ee624ce051256` | [ci-security-summary.json](ci/46598504430/ci-security-summary.json) |

The archived summaries match original ZIP member Git blob identities and SHA-256 values. SAST member SHA-256: `b2e2db7cc164883731a377ab875cbc6aaf9fc3effbb2591c3e49b6df5dba9c95`. Workflow member SHA-256: `3450daff79bb32b7ff458854fdf6a0b20370a46e2f6f046163202c680d54f425`. The original workflow summary's source_sast field remains pending because it describes P0.1 only; the separate SAST summary records P0.2. No historical report modified.

Bandit scanned 11 Python files: 33 LOW, 0 MEDIUM, 0 HIGH. Its synthetic B602 HIGH control was detected. Actionlint, zizmor (0 findings), Gitleaks and both earlier negative controls passed. All downloads used the original route. No inference called.

### Initial LOW finding triage

| Rule | Count | Interpretation and residual risk |
| --- | ---: | --- |
| B404 | 7 | Subprocess imports warrant scrutiny; not a demonstrated exploit. Retain findings. |
| B603 | 17 | Shell-free subprocess calls. Representative paths use argument arrays; Git object validation and operator-selected llama-server are distinct trust boundaries. Review executable provenance and arguments before production use. |
| B607 | 7 | Non-absolute executable paths (git/sysctl). Trusted runner/operator PATH is an assumption, not a security guarantee; consider explicit executable resolution and sanitized environment in hardening backlog. |
| B311 | 2 | Seeded PRNG shuffles experiment order, not credentials or cryptographic material. No cryptographic randomness claim. |

This is initial category-level triage, not individual false-positive waivers or full manual security review. All 33 findings remain in the original report. No medium/high findings from this scanner is not proof of absence of vulnerabilities.

**P0 implementation/runtime gate:** PASS at the tested revision. Repository-level required checks and Dependabot activation remain unverified; no branch protection or repository policy changes made. Full organizational enforcement acceptance remains pending. P1 integration can be developed on the draft independently, without treating those settings as established.

## P0.4 — Finding triage opened (2026-12-01)

After ADR-SECURITY-001 publication, [run 46601727387](https://github.com/edh-project/edh-adr-preflight/actions/runs/46601727387) failed the tracked-tree secret check (exit 23). All other workflow controls, SAST and fixture CI passed. The actual scanned merge revision was `cf36816ca22333ccf9f2fdc01b46a898aea07efc`; its verified parents were main and `dba3c8490cf1542adea197ca8938b7aea1efe350`. The previous green revision's evidence remains unchanged.

Original artifact 15464445876: ZIP SHA-256 `a6f24464854bd008c031a4f20431dc21adb2300876073fc506ecbc716a3fbe3b` matched API metadata; CRC verified. [Original failed summary](ci/46601727387/ci-security-summary.json), member SHA-256 `9860fb4438af135873f356c77c1575c0cf75a0199de8e248681b7f427ec5d16e`. The prior scanner intentionally did not publish match details; the finding identity is unknown.

The diagnostic increment keeps the same Gitleaks release, hash, exit policy and tracked-tree scope. A temporary private report is parsed only for validated rule identifier, tracked path and line range; no matched text, secret, fingerprint or raw report is uploaded. No exception, rule suppression or threshold change. Revalidation on the new revision is not an exact replay of the failed merge revision. If finding identity cannot be established, reproduce the historical tree as data before claiming resolution. Treat the finding as unclassified until triage.

### P0.4 localization and remediation candidate

[Diagnostic run 46602438174](https://github.com/edh-project/edh-adr-preflight/actions/runs/46602438174) reported one finding under the generic API-key rule at line 26 of ADR-SECURITY-001. The original sanitized summary is [preserved](ci/46602438174/ci-security-summary.json). Artifact 15463419919: ZIP SHA-256 `79cb844896fd36edece7e96ecf332b1fd3100eeae8b1256065acdd05f8d85f44`, member SHA-256 `7712ab0304ba2e5320d10cca6d35ddc5d9234f521966d08144445161073e43b7`. ZIP digest and CRC verified.

The reported source location was inspected in both historical merge checkouts. The ADR blob was identical (`d37a0036c9fc0866f3761970902463f9da2b5e37`). The identified line contains prose about Terraform state protection, scoped permissions and credentials; no credential value is present in that line. This is an apparent false positive at the reported location, not evidence of credential compromise. The exact regex match and original full-tree finding identity have not been independently reproduced. The public release binary could not be retrieved in the local diagnostic environment.

Clarify the prose in that row while retaining every requirement. Re-run the complete tracked-tree scan with the same tool, checksum, negative control and exit policy. No allowlist, rule suppression or threshold change. A passing new scan establishes acceptance only for its tested revision; it does not prove the causal mechanism of the earlier finding. Preserve both failed summaries.
