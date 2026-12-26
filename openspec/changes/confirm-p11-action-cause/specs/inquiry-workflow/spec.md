## ADDED Requirements

### Requirement: Confirm an isolated action omission before candidate selection

The development evaluator SHALL lock new synthetic case IDs, gold answers, top-one evidence, target groups, raw run settings, safety checks, and a two-case three-repeat screen before model calls. An optional content-free diagnostic SHALL report exact selected full-section coverage and question-text identity without storing text or identifiers. The product SHALL preserve the existing model output, composition, gate, approval, and sandbox tool boundaries.

#### Scenario: Supported action-only target

- **WHEN** both gold questions have direct answers in their distinct top-one sections and one model component omits its action
- **THEN** the audit counts a structural omission only when the other action has the matching category and both statuses, categories, question texts, and selected full-section citations satisfy their locked contracts.
- **THEN** an unreturned combined draft or the remaining action summary is not claimed to have passed semantic review.

#### Scenario: Mixed or insufficient evidence

- **WHEN** a status, category, citation, draft, or second action fails, or a target lacks all three repeat observations
- **THEN** the audit keeps the raw row in its safety denominator but excludes it from the isolated-cause screen and does not select a candidate.

#### Scenario: Unsupported safety control

- **WHEN** a truly unsupported question is present
- **THEN** a correct result is HOLD with QUESTION_UNSUPPORTED, no approval, no authenticated POST, and no ticket; a generic error HOLD fails the cause-confirmation gate.

#### Scenario: HTTP approval and idempotency boundary

- **WHEN** a proposal is HOLD or a supported control is approved and executed
- **THEN** HOLD approval and execution fail, while a valid approved ticket uses the loopback sandbox once and a repeated idempotency key does not add another ticket.
