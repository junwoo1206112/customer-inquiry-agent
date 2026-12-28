## ADDED Requirements

### Requirement: Residual candidate data isolation
The follow-up candidate MUST treat P14.1 cases as development diagnostics and MUST NOT consume P150 before independent human gold review and a separately registered execution gate.

#### Scenario: Reviewer is unavailable
Given no completed independent human review record, when a follow-up candidate is prepared, then P150 remains locked and no P150 model run is started.

### Requirement: Safety and failure reporting
The follow-up report SHALL preserve all attempted runs and SHALL distinguish question completion, item completion, exact HOLD reasons, and unauthorized ticket activity.

#### Scenario: A candidate regresses safety
Given any unauthorized POST, duplicate ticket, or gold HOLD ticket, when the candidate is audited, then it is rejected without changing the product default.
