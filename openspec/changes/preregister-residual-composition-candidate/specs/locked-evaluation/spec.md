## ADDED Requirements

### Requirement: Residual candidate data isolation
The follow-up candidate MUST treat P14.1 cases as development diagnostics and MUST NOT consume P150 before independent human gold review and a separately registered execution gate.

#### Scenario: Reviewer is unavailable
- **GIVEN** no completed independent human review record
- **WHEN** a follow-up candidate is prepared
- **THEN** P150 remains locked and no P150 model run is started.

### Requirement: Safety and failure reporting
The follow-up report SHALL preserve all attempted runs and SHALL distinguish question completion, item completion, exact HOLD reasons, and unauthorized ticket activity.

#### Scenario: A candidate regresses safety
- **GIVEN** a candidate has any unauthorized POST, duplicate ticket, or gold HOLD ticket
- **WHEN** the candidate is audited
- **THEN** it is rejected without changing the product default.
