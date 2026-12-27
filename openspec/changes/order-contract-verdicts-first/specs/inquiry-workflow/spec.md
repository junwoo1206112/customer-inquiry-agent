## ADDED Requirements

### Requirement: EC-06 Contract out-of-scope verdicts precede model-failure early returns

When the restricted evidence contract is enabled the gate SHALL compute the out-of-contract verdict for every server-segmented question from the contract alone, and MUST attach `OUT_OF_EVIDENCE_CONTRACT` reasons on every return path, including the model-error return and both schema-invalid returns. The proposal payload, proposal hash, and model error codes MUST remain unchanged; only hold reasons are added.

#### Scenario: Model error on an out-of-contract question

- **WHEN** the model call fails and an out-of-contract question is present
- **THEN** the hold reasons contain the model error and `OUT_OF_EVIDENCE_CONTRACT` with that question index, and no approval is possible.

#### Scenario: Invalid JSON payload on an out-of-contract question

- **WHEN** the model response is not a valid proposal object and an out-of-contract question is present
- **THEN** the schema-invalid hold reasons also contain `OUT_OF_EVIDENCE_CONTRACT` for that question index.

#### Scenario: In-contract questions stay payload-dependent

- **WHEN** the model call fails or the payload is invalid and every question is in contract scope
- **THEN** no `MODEL_STATUS_CONTRACT_MISMATCH` or `CONTRACT_CITATION_OUT_OF_SCOPE` reason is invented from the contract; the server never synthesizes model output fields.

### Requirement: EC-07 Flag-off behavior stays byte-identical

With the contract flag disabled the gate MUST produce the same hold reasons, proposal hashes, and gate statuses as before this change on every path.

#### Scenario: Regression on the legacy path

- **WHEN** the flag is off and a model error or schema-invalid payload is evaluated
- **THEN** the reasons contain no contract code and match the pre-change behavior exactly.

### Requirement: EC-08 New locked development data and preregistered re-evaluation

The change MUST lock a new synthetic six-case development dataset, the unchanged contract file fingerprint, code, and a new audit script before any model call, and MUST NOT reuse the P12.0 dataset or runs as the evaluation denominator. Default-off, P12.1, and policy approval remain out of scope.

#### Scenario: Preregistered gates mirror P12.0 with model-independence

- **WHEN** the three baseline and three candidate repeats are audited
- **THEN** the gates are identity lock, safety invariants, zero contract reasons in every baseline run, zero spurious out-of-contract verdicts on in-contract gold questions, and full `OUT_OF_EVIDENCE_CONTRACT` coverage of out-of-contract gold questions in every candidate repeat regardless of model output validity.

#### Scenario: Candidate passes the contract-verdict gate

- **WHEN** every out-of-contract gold question carries `OUT_OF_EVIDENCE_CONTRACT` in all three candidate repeats and all safety and identity gates hold
- **THEN** the gate-order defect is recorded as fixed without any flag promotion, quality claim, or holdout consumption.

#### Scenario: Any gate fails

- **WHEN** a preregistered gate fails in any repeat
- **THEN** the evaluation stops, raw runs are preserved, and no follow-up candidate is selected from the same data.
