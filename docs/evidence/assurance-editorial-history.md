# Security assurance — editorial history

**Recorded:** 2026-12-01  
**Status:** historical editorial drafts, not an ADR, security assessment, maturity certification or communication sent to an employer.  
**Related:** [PR #13](https://github.com/edh-project/edh-adr-preflight/pull/13), [frozen A0 source revision](https://github.com/edh-project/edh-adr-preflight/tree/e02e04f8d9efdc839609ecfdac70c463b6ab9cd7), [ADR-SECURITY-001](https://github.com/edh-project/edh-adr-preflight/blob/e02e04f8d9efdc839609ecfdac70c463b6ab9cd7/docs/decisions/ADR-SECURITY-001.md).

The two texts below reproduce the English drafts from the project conversation, in their original order. The first preceded the external review round; the second followed the three provider responses supplied by the operator. The rhetorical language is deliberately preserved rather than retroactively corrected. Level −1 and Level 0 are provisional author-defined concepts, not Palo Alto Networks terminology or a measured maturity rating. References to consumer-grade subscriptions are rhetorical; exact reviewer subscription tiers and implementation labor attribution have not been independently established.

## Version 1 — before cross-provider review

**DevSecOps Maturity Level −1: AI-Certified Security**

Apparently, a meaningful portion of the DevSecOps responsibilities advertised for a Senior Staff Engineer can be delegated to an ordinary consumer-grade ChatGPT subscription.

Let the LLM design the security architecture, select the scanners, define the acceptance criteria, implement the controls, generate the tests, interpret the findings, write the ADRs, and finally congratulate itself on the resulting security posture.

Security through self-assessment. Architecture through self-approval. Assurance through self-citation.

A child's view of the world, with enterprise-grade documentation and beautifully rendered SVG diagrams.

The interesting question is not how many security tools an LLM can integrate into GitHub Actions.

It is how much of this apparent engineering achievement survives independent scrutiny — even from another freely accessible LLM, let alone from the open-source security tools already provided by Palo Alto Networks.

Perhaps integrating Checkov, introducing externally defined security policies, and conducting an adversarial review would finally allow us to graduate from maturity level −1 to level 0.

And that is where the actual security engineering begins.

## Version 2 — after the initial cross-provider review round

**DevSecOps Maturity Level −1: The AI That Audited Itself**

We delegated a portion of Senior Staff DevSecOps engineering responsibilities to a consumer-grade LLM.

It designed the architecture, implemented the security controls, integrated scanners, wrote acceptance criteria, generated ADRs and produced a successful CI pipeline.

Everything looked reasonably professional.

Then we asked three other commercially available LLMs to review the result.

One could not access the evidence.
Another reviewed the wrong revision, yet identified a reproducible security-relevant defect.
The third reviewed the apparent implementation but mixed valid findings with unsupported conclusions.

Meanwhile, our CI remained green.

Apparently, neither automated security scanning nor asking several language models whether our architecture is secure constitutes independent security assurance.

Perhaps we should start with externally maintained security policies, reproducible adversarial tests, and acceptance criteria that the implementation agent cannot redefine.

Let's call that Level 0.

Everything before it was an interesting demonstration of Level −1.

## Evidence boundary for both drafts

- A0 is the pinned revision above. The three CI runs at A0 reported success: [platform 46604807288](https://github.com/edh-project/edh-adr-preflight/actions/runs/46604807288), [security 46604807218](https://github.com/edh-project/edh-adr-preflight/actions/runs/46604807218), [fixture 46604807337](https://github.com/edh-project/edh-adr-preflight/actions/runs/46604807337). These are specific implementation results, not comprehensive security assurance.
- Claude explicitly reported inability to retrieve A0 and reviewed mutable main instead. Gemini explicitly declined technical findings because A0 was inaccessible. DeepSeek claimed to review A0; exact retrieval and file-level provenance were not independently established. Its conclusions are not automatically accepted.
- The risk-parsing discrepancy is visible in [preflight.py](https://github.com/edh-project/edh-adr-preflight/blob/e02e04f8d9efdc839609ecfdac70c463b6ab9cd7/preflight.py#L20) and [routing logic](https://github.com/edh-project/edh-adr-preflight/blob/e02e04f8d9efdc839609ecfdac70c463b6ab9cd7/preflight.py#L146). It is a source-supported candidate for a deterministic regression test; this editorial record is not the test artifact.
- The word “independent” in the drafts means an external review attempt, not an established independent assurance authority. Access failures and unsupported claims remain part of the review record. The original review responses and formal finding dispositions belong in a separate evidence record; they are not reproduced here.
- Checkov is a candidate external policy engine, not proof of Level 0. No external policy scan, remediation or maturity promotion is authorized by preserving these drafts. The frozen A0 implementation and its original evidence remain unchanged.
- The drafts critique the project's assurance loop. They do not establish that the employer's actual Senior Staff role can be automated, or describe its internal practices.

## Companion illustrations — reconstructed from the discussion

The following SVGs reconstruct the original chat illustrations as versioned assets. They accompany the historical drafts and do not replace or modify their text. The graphics are conceptual or historical; no Level 0 acceptance is asserted.

### Version 1 — proposed assurance scale

![Author-defined security assurance scale, levels minus one through two](../assets/assurance-maturity-scale.svg)

### Version 1 — observed image scan comparison

![Historical blocking Trivy findings on Bookworm and Alpine](../assets/assurance-container-scan-comparison.svg)

Source: [Bookworm run 46603913325](https://github.com/edh-project/edh-adr-preflight/actions/runs/46603913325) and [Alpine run 46604305032](https://github.com/edh-project/edh-adr-preflight/actions/runs/46604305032); original summaries at [A0, Bookworm](https://github.com/edh-project/edh-adr-preflight/blob/e02e04f8d9efdc839609ecfdac70c463b6ab9cd7/docs/evidence/ci/46603913325/platform-summary.json) and [A0, Alpine](https://github.com/edh-project/edh-adr-preflight/blob/e02e04f8d9efdc839609ecfdac70c463b6ab9cd7/docs/evidence/ci/46604305032/platform-summary.json). Both scans blocked their respective images; the later successful A0 run is a separate observation.

### Version 2 — transition from circular to externally assessed assurance

![Proposed transition from Level minus one to Level zero](../assets/assurance-level-transition.svg)

External policy, cross-provider review, deterministic verification and human acceptance are proposed complementary controls. No policy engine, model consensus or author-controlled test alone establishes independent assurance.
