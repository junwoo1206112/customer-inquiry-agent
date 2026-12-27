## ADDED Requirements

### Requirement: P13-01 Representative numbers and reproduction paths match the P12 verdicts

The README results table SHALL include the P12.1 holdout paired evaluation as a representative row with its paired-repeat numbers, safety counts, and the default-off verdict, and the handoff and phase documents SHALL keep the P12 chain with commit and CI links. A deterministic documentation test SHALL verify that the latest-state strings and evidence links exist and that stale not-started phrasing for the P12 phases is absent.

#### Scenario: Documentation consistency gate

- **WHEN** the documentation test scans README, PROJECT_STATE, NEXT_PHASES, and HANDOFF
- **THEN** the P12.1 verdict links and the P13-waiting state are present and no "P12.0 not started", "P12.0.1 not started", or "P12.1 not started" phrasing remains.

### Requirement: P13-02 Default-value decision recorded without promotion

The phase SHALL record the default-value decision for `RESTRICTED_EVIDENCE_CONTRACT` with its rationale, and because the decision keeps the flag off, install, upgrade, and rollback path verification SHALL be recorded as not applicable. The environment example SHALL document the flag and its draft-contract caveat.

#### Scenario: Default stays off with rationale

- **WHEN** the decision is recorded in the phase evidence and handoff
- **THEN** the rationale names the undecided policy scope, the model output bottleneck, and the small synthetic sample, and no product default changes.

#### Scenario: Environment example documents the flag

- **WHEN** a reader opens `.env.example`
- **THEN** `RESTRICTED_EVIDENCE_CONTRACT` appears with its default off value and a note that the contract file is a human-approval-pending synthetic draft.

### Requirement: P13-03 Portfolio card reflects the P12 verdicts with publication evidence

The public portfolio card SHALL be updated to the P12 verdicts with paired-repeat representative numbers and the synthetic, local-only, small-sample limits shown together, and the publication SHALL record the card repository commit, the live page verification, and screenshots at desktop and mobile widths. The card MUST NOT present the result as real customer performance or public-server quality.

#### Scenario: Published card verification

- **WHEN** the updated card is published
- **THEN** the evidence file records the repository commit SHA, live URLs, rendering widths, and the displayed numbers, and the project repository keeps the default-off product behavior unchanged.
