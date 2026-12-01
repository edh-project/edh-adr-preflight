# Engineering evidence snapshot

**Scope:** ADR preflight reference implementation. This page distinguishes original CI evidence, author-reported local inference, and proposed work. All cases below are synthetic; no production deployment or execution authorization is demonstrated.

## Original CI results

| Case | Decision recorded | Expected CLI exit | Execution authorized | Original report |
| --- | --- | ---: | --- | --- |
| Compatible fixture | ALLOW (preflight only) | 0 | false | [clean.json](ci/45622863474/clean.json) |
| Conflicting fixture | REVIEW | 2 | false | [conflict.json](ci/45622863474/conflict.json) |
| Incomplete fixture | REJECT | 3 | false | [incomplete.json](ci/45622863474/incomplete.json) |
| Changed-ADR PR | REJECT | — | false | [pr.json](ci/45569140916/pr.json) |

The fixture workflow completed successfully, including unit tests and the exit-code assertions. The structural PR check failed as expected: its report identifies missing rollback and an unresolved placeholder. No semantic review was run in that PR check. Fixture findings are canned, not model outputs. ALLOW is not permission to execute or deploy.

- Fixture CI: <https://github.com/edh-project/edh-adr-preflight/actions/runs/45622863474>
- Executed revision: <https://github.com/edh-project/edh-adr-preflight/commit/863c412c774b2c20daaffc5fa417867c75ab037e>
- Structural PR check: <https://github.com/edh-project/edh-adr-preflight/actions/runs/45569140916>
- Structural check report records trusted base `dce9e0343554e7566c3bf00c9cb394c3324c53bb` and candidate head `b538f91d4903e5028aa0d4a8ddcf6d81e90d3714`.

### Artifact provenance

The four JSON files are exact original members of the two downloaded Actions artifacts, not reconstructed summaries. The downloaded ZIP SHA-256 values matched the Actions API artifact digests. The ZIP containers are not duplicated here. File hashes below cover exact member bytes, not claims of semantic correctness.

| Run / artifact ID | SHA-256 of downloaded ZIP |
| --- | --- |
| 45622863474 / 15025581122 | `00cafdd1d085d8b83853ae462c3fb7b995f806c203ee30870374eb7cbd6a8c9d` |
| 45569140916 / 15001651368 | `7fe4076eb383811ac9c28bf235458f8c0233cd5901d9edcbe4fcbb9d7ca5c4b7` |

| File | SHA-256 |
| --- | --- |
| clean.json | `4ebf7336750485649af76937e3bb5319c59aab302343c1e6d9fe1f08dba70785` |
| conflict.json | `437168860264a6d2b1725046b1980cc4a1ebd1361743f6ef1d72a5ee27c10ee8` |
| incomplete.json | `ad9e70010b8d647fdd0de8d0f2b07ca06f33ef4c3422e9415728b3871dd667f3` |
| pr.json | `4936d124dc986bb1641d89f01adf3efbb6ac52727b418914f886491d2fb32c15` |

## Reproduce deterministic fixtures

In a disposable checkout at the fixture-run revision, with Python 3.10+:

```sh
python3 -m unittest discover -s tests -v
python3 preflight.py --mode fixture --case clean --output reports/clean.json
python3 preflight.py --mode fixture --case conflict --output reports/conflict.json
python3 preflight.py --mode fixture --case incomplete --output reports/incomplete.json
```

Exit 2 and 3 in the last two commands are intentional. Compare decisions and source/policy hashes with the archived reports; do not assume the whole report is deterministic across runtime versions. The archived outputs are historical CI evidence, not a claim that this new documentation PR reran those historical jobs.

## Other evidence already in Git

- Local matched-pair evaluation (author report): both structurally valid ADRs were routed to REVIEW. Both models reported conflict findings on the conflicting variant, none on the compatible variant; the aggregate decisions were identical. Original adapter failures and limitations are documented. <https://github.com/edh-project/edh-adr-preflight/blob/94ce5e4a8529956fba7ffc91f9f1db190827930d/docs/evidence/adr-live-matched-pair.md>
- Hosted inference feasibility (published minimized derivative, not original raw provider responses): 18/18 valid and 10/18 exact in the first hosted run, with 11 false positives and 0 false negatives on this small development corpus. <https://github.com/edh-project/edh-adr-preflight/blob/94ce5e4a8529956fba7ffc91f9f1db190827930d/docs/research/r10/evidence/first-hosted/evidence.json>
- Hosted repeat (published minimized derivative): <https://github.com/edh-project/edh-adr-preflight/blob/94ce5e4a8529956fba7ffc91f9f1db190827930d/docs/research/r10/evidence/hosted-repeat/evidence.json>. Repeatability on this corpus is not correctness or production validation.

## Implementation boundary

Deterministic preflight, structured review validation and a manually dispatched BYOI adapter are implemented reference capabilities. Integrated execution, production cloud delivery, risk classification, broad accuracy, enterprise adoption and measured cost savings are not established by this evidence. Further hardening and reproducibility work should be accepted against concrete test results, not additional research claims.
