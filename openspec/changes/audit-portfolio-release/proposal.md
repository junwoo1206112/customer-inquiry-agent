# Portfolio release audit

## Why

The public card highlights a pre-hardening model result while newer P7 evidence has a lower success count on a different synthetic holdout. P7 reproduction commands reuse existing output paths. Local trust boundaries are easy to overread as guarantees for real input or every caller. Before portfolio handoff, make the evidence and limits explicit.

## What changes

- Audit public links, current source, test/CI evidence, and A/B/C findings.
- Correct portfolio and README wording to distinguish fixture, historical model, and latest synthetic model evidence without implying a trend across datasets.
- Use unique paths in reproduction commands and state that comparator `promote` means preregistered gate pass, not a default-setting decision.
- Document PII screening and local sandbox trust boundaries; retain local-only scope.

No runtime, model, approval, or ticket behavior changes are included.

## Remaining work

The portfolio is not closed while the public card PR is draft. Record an ordered F0 publication and F1 post-publication evidence phase. Later local model work and a possible public execution server remain separate in `harden-quality-evidence`.

During F1, the existing GitHub blob video link returned an HTML file page without a playable `<video>` element. A direct raw URL started a download. Add a small browser player page to the static portfolio, label the fixture scope, and link the card to it before closing F1.
