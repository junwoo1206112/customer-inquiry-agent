## ADDED Requirements

### Requirement: Optional supported-status guidance

The system SHALL default the per-question supported-status guidance off. When enabled, it SHALL ask the model to treat an explicit prohibition, limit, procedure or period as a supported answer when the retrieved document directly answers the question. It SHALL leave the model response and server gate authoritative.

#### Scenario: Explicitly prohibited action

- **WHEN** a retrieved section explicitly says the requested action is not allowed
- **THEN** the model may propose `SUPPORTED` with an exact citation; the server still validates the full proposal and approval remains separate.

#### Scenario: Related but unanswered question

- **WHEN** a retrieved section shares words with a question but does not answer it
- **THEN** a `SUPPORTED` model proposal does not bypass citation, draft or HOLD checks, and false PROPOSED is a candidate stop condition.
