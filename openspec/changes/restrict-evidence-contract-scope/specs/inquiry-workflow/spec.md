## ADDED Requirements

### Requirement: EC-01 Server-owned restricted evidence contract file

The system SHALL load a versioned evidence contract from `fixtures/evidence_contract.json` only when `RESTRICTED_EVIDENCE_CONTRACT` is enabled, and MUST reject invalid files with a fixed error before any proposal is created. The loader MUST derive a deterministic fingerprint over the canonical contract content, and the contract SHALL NOT be derived from model output, retrieval scores, or citation string matching.

#### Scenario: Draft contract loads with stable fingerprint

- **WHEN** the flag is on and the contract file is synthetic, marked `draft-pending-human-approval`, and bound to the loaded corpus version
- **THEN** the loader returns bindings with their answer sections and sentences and the same file always yields the same fingerprint.

#### Scenario: Tampered or non-draft contract is rejected

- **WHEN** the file claims an approved policy status, is not synthetic, binds a different corpus version, duplicates a binding id, omits trigger terms, uses a category that differs from a bound section, references an unknown section, or lists a sentence that is not an exact sentence of a bound section
- **THEN** loading fails with a fixed error and no proposal is created from that contract.

### Requirement: EC-02 Deterministic per-question contract scoping

When the contract is enabled the gate MUST evaluate every server-segmented question independently of the model output. A question is in contract scope only when at least one binding's trigger term and application condition both match the question segment under the existing normalization rules; all other questions MUST receive an `OUT_OF_EVIDENCE_CONTRACT` hold reason. The server MUST NOT fill question status, citations, drafts, or ticket actions from the contract.

#### Scenario: Out-of-contract question is held regardless of model claim

- **WHEN** a question is outside every binding and the model marks it SUPPORTED with an otherwise valid citation
- **THEN** the proposal is HOLD with `OUT_OF_EVIDENCE_CONTRACT` for that question index and no ticket can be approved.

#### Scenario: In-contract question keeps existing gates

- **WHEN** a question matches a binding and the model returns a valid proposal
- **THEN** no contract reason is added and the existing schema, coverage, citation, conflict, draft, and action gates still apply unchanged.

### Requirement: EC-03 Contract-model disagreement is surfaced, never repaired

When the contract is enabled and an in-contract question is answered UNSUPPORTED or UNCERTAIN by the model, the gate MUST add `MODEL_STATUS_CONTRACT_MISMATCH` with the model status and binding ids. When an in-contract SUPPORTED question cites no valid citation from the binding's registered answer sections, the gate MUST add `CONTRACT_CITATION_OUT_OF_SCOPE`. The gate MUST NOT promote the question to SUPPORTED, add citations, or modify the draft.

#### Scenario: Model misjudgment on an in-contract question is visible

- **WHEN** a binding-covered question is answered UNSUPPORTED by the model
- **THEN** the hold reasons contain both `QUESTION_UNSUPPORTED` and `MODEL_STATUS_CONTRACT_MISMATCH` with the binding ids and the reason is not counted as a correct unsupported verdict.

#### Scenario: Unbound evidence on an in-contract question is held

- **WHEN** an in-contract SUPPORTED question cites only sections outside the binding's answer sections
- **THEN** the proposal is HOLD with `CONTRACT_CITATION_OUT_OF_SCOPE` for that question index.

### Requirement: EC-04 Approval binding includes the contract fingerprint

While the contract is enabled, the approval binding MUST include the contract fingerprint, and an approval recorded under one contract MUST NOT execute after the contract content changes. When the flag is off the binding MUST remain byte-identical to the existing approval binding.

#### Scenario: Contract change after approval blocks execution

- **WHEN** a reviewer approves a PASS proposal and the contract file is modified before execution
- **THEN** execution fails with the existing approval-invalidation 409 path and no sandbox POST occurs.

#### Scenario: Flag off keeps the existing binding

- **WHEN** the contract flag is disabled
- **THEN** approval binding fields and hold reasons are identical to the pre-change behavior and no contract reason code appears.

### Requirement: EC-05 Preregistered development gate before model calls

The change MUST lock new synthetic development rows, the draft contract file, code, and audit settings before any model call, with dataset and contract SHA-256 recorded in the preregistration. Baseline and candidate runs MUST differ only in the contract flag and share model digest, corpus, prompts, device, seed, and timeout. Promotion to default on and any P12.1 holdout MUST remain out of scope, and undecided policy scope MUST stay recorded in the interview ledger.

#### Scenario: Preregistered gates are safety, verdict, and binding checks

- **WHEN** the three candidate repeats are audited
- **THEN** the gates are: no unapproved POST and no duplicate tickets; HOLD rows produce no approvals or tickets; bounded timeouts and latency; zero `OUT_OF_EVIDENCE_CONTRACT` on in-contract gold questions; every out-of-contract gold question covered in every candidate repeat; zero contract reasons in every baseline run; and approved candidate rows execute with the manifest contract fingerprint. Model proposal quality is measured, not gated.

#### Scenario: Candidate passes mechanism gates without quality claims

- **WHEN** all preregistered safety and deterministic contract gates pass in the three candidate repeats
- **THEN** the phase is recorded as a default-off mechanism evaluation and neither flag promotion nor semantic policy approval is claimed.

#### Scenario: Any preregistered gate fails

- **WHEN** a safety invariant, contract verdict rule, or binding check fails in any repeat
- **THEN** the evaluation stops at the preregistered stopping condition, raw runs are preserved, and no follow-up candidate is selected from the same data.
