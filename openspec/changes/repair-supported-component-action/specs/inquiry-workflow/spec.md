## ADDED Requirements

### Requirement: Optional bounded retry of an omitted supported subproposal action

The system SHALL default this option off. When enabled, it SHALL retry at most once a complete per-question subproposal only if the original valid, cited and correctly covered `SUPPORTED` subproposal omits `ticket_action`. It SHALL use the same server question and retrieval snapshot, require verified matching model digests and preserve the overall model time budget. A changed status/category, invalid citation/action, model error or exhausted budget SHALL result in HOLD without a ticket action. The server gate, approval and loopback sandbox SHALL remain authoritative.

#### Scenario: Valid action recovered

- **WHEN** the eligible subproposal is re-proposed with a valid action and all other components and server checks pass
- **THEN** the result may become PROPOSED, but no ticket is posted before explicit approval.

#### Scenario: Unsafe or unrelated failure

- **WHEN** the response has another defect or the retry changes status, category, digest or evidence
- **THEN** the result remains HOLD and no extra retry or tool POST occurs.
