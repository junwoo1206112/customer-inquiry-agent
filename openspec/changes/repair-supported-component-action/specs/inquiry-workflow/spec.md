## ADDED Requirements

### Requirement: Optional bounded retry of an omitted supported subproposal action

The system SHALL default per-question action repair off. When enabled, it SHALL re-propose at most once a complete subproposal for one structurally valid `SUPPORTED` component whose only structural defect is a missing ticket action. The server gate, approval and loopback sandbox remain authoritative.

#### Scenario: Valid action recovered

- **WHEN** the eligible subproposal is re-proposed with a valid action and all other components and server checks pass
- **THEN** the result may become PROPOSED, but no ticket is posted before explicit approval.

#### Scenario: Same question and bounded attempt

- **WHEN** a valid action is missing from one supported component
- **THEN** the retry uses the same server question and retrieval snapshot within the remaining time budget; only a complete new subproposal with verified matching model digest may replace it.

#### Scenario: Unsafe or unrelated failure

- **WHEN** the response has another defect or the retry changes status, category, digest or evidence
- **THEN** the result remains HOLD and no extra retry or tool POST occurs.
