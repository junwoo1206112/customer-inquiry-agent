## ADDED Requirements

### Requirement: P14-01 Bounded single repair retry for a failed question component

When `MODEL_COMPONENT_REPAIR` is enabled the per-question provider SHALL retry a failed question component at most once, with a fixed corrective instruction describing the failure stage and no raw model output. The repair MUST respect the total model time budget, the retry time limit, and the model digest consistency check, and MUST NOT target `MODEL_TIMEOUT` or transport errors.

#### Scenario: Repair call boundaries

- **WHEN** a repair is attempted
- **THEN** it applies to an inner component response that fails JSON parsing or to a composition failure attributed to a specific question index, uses the bounded retry timeout inside the remaining total budget, and verifies the model digest before accepting the repaired component.

#### Scenario: Inner parse failure recovers

- **WHEN** a question component returns invalid JSON and the one repair call returns a schema-valid component
- **THEN** composition proceeds with the repaired component and the final combined proposal still passes the full product gate.

#### Scenario: Repair fails or invalid again

- **WHEN** the repair call fails, exceeds the budget, mismatches the digest, or the recomposed proposal still fails validation
- **THEN** the original failure is reported with a fixed repair outcome code, no partial proposal is stored, and no second repair is attempted.

### Requirement: P14-02 Whole-replacement and unchanged product boundaries

A repair MUST replace the entire failed component and re-run the composition from scratch; the provider MUST NOT merge fields from the failed and repaired components. The flag-off behavior SHALL remain byte-identical to the current per-question path, and the approval binding, gates, and loopback sandbox MUST remain unchanged.

#### Scenario: Flag off regression

- **WHEN** the flag is disabled
- **THEN** no repair call is made and the result, reasons, and prompt version match the pre-change behavior.

#### Scenario: Category repair uses a fixed enum value only

- **WHEN** a category-mismatch failure is repaired
- **THEN** the corrective instruction names the expected category from the allowed category enum, never free text from the model.

### Requirement: P14-03 Locked evaluation with repair-isolated pairing

The change SHALL lock a new synthetic six-case development dataset, code, and audit settings before any model call, and SHALL evaluate a baseline (repair off) and candidate (repair on) under identical conditions for three repeats each, with the contract flag off in both to isolate the repair effect.

#### Scenario: Preregistered gates and precondition

- **WHEN** the audit reads the six runs
- **THEN** the gates are identity lock, safety invariants, supported-success preservation, and a strict reduction of `MODEL_INVALID_JSON` cases in the candidate in every repeat, and the measurement precondition requires at least two baseline `MODEL_INVALID_JSON` cases; otherwise the evaluation stops and the default stays off.

#### Scenario: Candidate passes the repair gates

- **WHEN** safety and preservation hold and the candidate strictly reduces `MODEL_INVALID_JSON` cases in every repeat
- **THEN** the phase is recorded as a default-off mechanism pass without promotion or quality claims.

#### Scenario: Precondition or gate failure

- **WHEN** the baseline has fewer than two `MODEL_INVALID_JSON` cases or any gate fails
- **THEN** the evaluation stops, raw runs are preserved, and no follow-up candidate is selected from the same data.
