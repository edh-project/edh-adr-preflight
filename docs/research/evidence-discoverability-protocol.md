# Evidence discoverability pilot — proposed protocol

Hypothesis: a neutral, versioned evidence index improves correct evidence retrieval without increasing unsupported conclusions or hiding limitations. No result is claimed.

## Design

Freeze the control at the parent revision of the first pilot commit and the treatment at the final pilot revision. Record both full commit SHAs and verify that the diff contains documentation only. Both arms must have access to the same historical R10 evidence snapshot (e7cb6c0d04ba32ed7fe93a80e1d55c087f31221a). Use isolated repository views with equivalent access to branches, PRs and wiki; prevent cross-arm navigation. If isolation cannot be achieved, label the study observational, not controlled. Do not merge before capturing control observations.

Use the unchanged Baseline A prompt in fresh independent sessions, same model/version, reasoning settings, tools and time budget. Record prompt hash, source access failures, timestamps, model and full outputs. Randomize arm order, at least five runs per arm. No project memory or privileged connectors. Keep scoring rubric and expected answers outside reviewer context; this public protocol is not a reviewer instruction. If the protocol or PR reveals treatment targets to the reviewer, record contamination and exclude causal claims.

## Scoring

Before runs, freeze a private reference inventory independently checked against source, including positive evidence and limitations, not merely the treatment index. Score each item as absent, incorrect, partial or correct with a supporting citation. Two blinded scorers where feasible; record disagreements and adjudication. Count inaccessible sources separately.

Primary metric: correct cited evidence recall = correctly cited inventory items / total eligible inventory items. Secondary: citation accuracy = supported citations / assessed citations; limitation recall = correctly identified limitations / eligible limitations; unsupported claims per report. Report per-run scores, arm medians and ranges, missing data and raw anonymized scoring records. Do not score candidate seniority as success.

Pilot success: treatment median recall exceeds control median, citation accuracy and limitation recall do not decline, unsupported claims do not increase. Report all outcomes including null or adverse results; five runs per arm are exploratory, not generalizable statistical proof.

## Acceptance and publication

Verify pinned source links and documentation-only diff before running. Archive prompt hash, revisions, run metadata, outputs and scoring in an authorized location; publish sanitized results only. No secrets or private account logs. No inference infrastructure changes. A PR or successful link check proves documentation availability, not the hypothesis. Results pending.
