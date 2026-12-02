# Evidence-Gated Completion in Agentic SDLC — public ERR dashboard v2

![Historical reproduction dashboard](err-dashboard.svg)

[Corpus discrepancy details](corpus-discrepancy.svg) · [Intermediate result analysis](intermediate-results.svg) · [Corpus comparison table](corpus-comparison.md) · [v2 specification](SPECIFICATION.md)

**Status:** historical operator-transcript preview, not an authenticated export from the private evidence repository. The dashboard displays the historical reported result; public CI independently checks the pinned public reference group sizes and disclosure consistency.

## Corpus discrepancy

![Corpus discrepancy analysis](corpus-discrepancy.svg)

[View the comparison table](corpus-comparison.md) · [View intermediate result chart](intermediate-results.svg)

## Disclosure inputs

[Aggregate manifest](manifest.json) · [Corpus comparison JSON](corpus-comparison.json) · [Claim classification JSON](claims-summary.json) · [Pinned public source](https://github.com/edh-project/edh-adr-preflight/tree/95d90a64ce972df0adbcbc18cb566d7fa1b41f0d)

No private raw evidence or credentials are published. The historical ERR acceptance gate and public rendering CI are distinct. The private exporter and automated delivery are not yet implemented. [Original v1 snapshot](https://github.com/edh-project/edh-adr-preflight/tree/d2ac1aca749411173e424f27abb93fab80427791/docs/evidence/egtc) remains immutable by reference.

## Visual CI and access scope

The Actions Job Summary now includes the three pinned visual panels and a report navigation table, followed by the detailed comparison. The same public view is available to every reader; authorized private views are a separate proposed capability. See [the presentation and authorization contract](SPECIFICATION.md#visual-presentation-and-future-authorization-v21).
