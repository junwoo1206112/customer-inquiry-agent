## ADDED Requirements

### Requirement: P15-01 Owner policy confirmation and contract status promotion

The owner's 2026-12-27 confirmation of the three interview items SHALL be recorded in the interview ledger, and the contract file `policy_status` SHALL be promoted from the draft marker to the owner-approved marker with an approval reference. The loader SHALL accept exactly the draft and the owner-approved markers and reject every other value, and binding content SHALL remain unchanged.

#### Scenario: Approved contract loads with unchanged bindings

- **WHEN** the contract file carries the owner-approved marker
- **THEN** the loader returns the same bindings, verdicts, and answers as before and the deterministic contract verdicts stay locked by the dataset validators.

#### Scenario: Other statuses still rejected

- **WHEN** the file claims any other approval or status value
- **THEN** loading fails with a fixed error and no proposal is created.

### Requirement: P15-02 Contract default promotion with reversal and test boundary

`RESTRICTED_EVIDENCE_CONTRACT` SHALL default to enabled, citing the P12.1 and P14.1 holdout gates as evidence without a new evaluation. The shared test settings helper SHALL pin the flag off for legacy tests, dedicated contract tests SHALL keep explicit values, and a documentation test SHALL verify the committed defaults for both the contract flag (on) and the repair flag (on) plus the contract approval marker.

#### Scenario: Ambient default after promotion

- **WHEN** the service runs with no environment overrides
- **THEN** the server-owned contract scope applies: in-contract questions keep all existing gates, out-of-contract questions receive `OUT_OF_EVIDENCE_CONTRACT` holds for human review.

#### Scenario: Explicit reversal

- **WHEN** `RESTRICTED_EVIDENCE_CONTRACT=0` is set
- **THEN** no contract reason is produced, verified by the pinned flag-off gate tests.

#### Scenario: Legacy tests keep their pre-promotion expectations

- **WHEN** the shared test settings helper builds settings without the flag
- **THEN** the contract stays off for that test scope so legacy contract and fixture tests are unaffected.

### Requirement: P15-03 Final representation alignment

README, the phase documents, the handoff, and the public portfolio card SHALL reflect the final state: repair and contract defaults on, undecided human-decision items reduced to the remaining ones (public deployment, independent gold review, model capability boundary), with synthetic, local-only, small-sample limits still shown.

#### Scenario: Documents and card match the final state

- **WHEN** the phase is recorded
- **THEN** no stale "default off" claim remains for the contract flag, the reversal is documented, and the card publication is verified with its commit and live-page evidence.
