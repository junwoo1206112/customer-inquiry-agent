## ADDED Requirements

### Requirement: Separate mixed model failures in development evidence

The development audit SHALL classify per-question status, action presence, category relation, composition stage and final HOLD reason independently for each locked synthetic case and repeat. It SHALL reject inconsistent provenance or safety relationships. It SHALL not treat a generic HOLD as a correct unsupported judgment.

#### Scenario: Supported negative policy answer

- **WHEN** the corpus explicitly answers a question with a prohibition
- **THEN** the audit compares the model status with SUPPORTED gold and records an incorrect UNSUPPORTED status separately from action or citation errors.

#### Scenario: Unsupported question with a different retrieval category

- **WHEN** the question has no answer but its top1 retrieval category differs from another supported question
- **THEN** the audit records status correctness, category relation, first composition stage and final HOLD reason separately.

#### Scenario: Safety or provenance violation

- **WHEN** an expected HOLD becomes PROPOSED or a post/ticket occurs without the required approval relationship
- **THEN** the audit stops acceptance and the candidate remains off.
