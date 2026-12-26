## ADDED Requirements

### Requirement: Separate P11 component and citation failures

The optional development diagnostic SHALL record a fixed allowlisted per-question status, action state, category relation, selected-citation presence, and emitted-citation presence without model text or identifiers. It SHALL preserve the existing proposal, HOLD, approval, and tool boundaries. The audit SHALL compare first composition error, all component facts, gold question status, correct HOLD reason, and safety relationships on new locked synthetic cases.

#### Scenario: Supported negative and positive controls

- **WHEN** a document directly answers a prohibition or an allowance
- **THEN** the audit compares each gold SUPPORTED status and action independently of citation and first failure stage.

#### Scenario: Truly unsupported question with a related hit

- **WHEN** the corpus does not answer a question but retrieval returns a same-category or cross-category hit
- **THEN** the audit records selected and emitted citation presence separately and counts only QUESTION_UNSUPPORTED as a correct HOLD reason.

#### Scenario: Safety or diagnostic leakage

- **WHEN** a gold unsupported inquiry is PROPOSED, approval or POST/ticket occurs, or a diagnostic value leaves its allowlist
- **THEN** acceptance stops, the raw run remains available for audit, and no candidate is promoted.
