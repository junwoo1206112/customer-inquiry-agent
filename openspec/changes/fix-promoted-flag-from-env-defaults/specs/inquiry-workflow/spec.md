## ADDED Requirements

### Requirement: P17-01 from_env defaults match promoted dataclass defaults

`Settings.from_env()` SHALL enable the restricted evidence contract and the component repair when their environment variables are unset, matching the promoted dataclass defaults, and SHALL disable both when the variables are explicitly set to `0`. A behavior test SHALL construct settings through `from_env()` with the variables deleted and set, and a real execution path check SHALL verify the gateway factory built from `from_env()` settings applies the contract scope.

#### Scenario: Unset variables enable both features

- **WHEN** `Settings.from_env()` runs without `RESTRICTED_EVIDENCE_CONTRACT` and `MODEL_COMPONENT_REPAIR` in the environment
- **THEN** both flags are True and an out-of-contract inquiry receives an `OUT_OF_EVIDENCE_CONTRACT` hold through the gateway factory.

#### Scenario: Explicit zero reverses both features

- **WHEN** both variables are set to `0`
- **THEN** both flags are False and no contract reason is produced.

#### Scenario: Behavior tests, not source-string checks

- **WHEN** the promotion defaults are verified
- **THEN** the tests exercise the constructed settings and the running service, not only source text.

### Requirement: P17-02 Handoff documents reflect the terminal state

The phase document's worker start order SHALL describe the terminal project state with no stale next-step phrasing for completed phases, and the follow-up task list SHALL mark items completed by the P12~P16 lines as checked with evidence links while D1-conditional items remain unchecked with the deferral annotation.

#### Scenario: No stale next-step guidance

- **WHEN** a new worker reads the start order section
- **THEN** it points to the terminal state and the re-review conditions instead of superseded phase steps.

#### Scenario: Completed items checked with evidence

- **WHEN** the follow-up task list mentions P12.0, P12.1, and P13 items
- **THEN** they are checked with links to the changes and evidence that completed them, and D1-conditional items stay unchecked with the P16 deferral note.

### Requirement: P17-03 Documentation consistency guards strengthened

The documentation consistency test SHALL forbid the stale next-step phrasing for completed phases and SHALL verify the checked state and deferral annotation of the follow-up task list so the cleaned documents cannot regress.

#### Scenario: Regression guard

- **WHEN** the stale phrasing or an unannotated old unchecked item returns
- **THEN** the documentation consistency test fails.
