## ADDED Requirements

### Requirement: P14-07 Repair default on with explicit off reversal

The `MODEL_COMPONENT_REPAIR` default SHALL be enabled, and every existing test that relied on the previous default SHALL pin the flag explicitly. The environment example SHALL document the default and the explicit off reversal, and the restricted evidence contract default SHALL remain off.

#### Scenario: Default behavior after promotion

- **WHEN** a multi-question proposal runs with no environment overrides
- **THEN** a failed question component receives one bounded repair retry and the final combined proposal still passes the full product gate unchanged.

#### Scenario: Explicit reversal

- **WHEN** `MODEL_COMPONENT_REPAIR=0` is set
- **THEN** no repair call is made and the behavior matches the pre-promotion default, verified by the pinned flag-off tests.

#### Scenario: Contract default unchanged

- **WHEN** the promotion is committed
- **THEN** `RESTRICTED_EVIDENCE_CONTRACT` stays off because the policy scope remains undecided.
