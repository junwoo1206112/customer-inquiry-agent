## ADDED Requirements

### Requirement: P16-01 Final decision records without behavior change

The owner's delegated decisions on the three remaining items SHALL be recorded in the interview ledger with rationale, and no product default, gate, contract, or sandbox behavior SHALL change in this change. The portfolio card SHALL remain as published.

#### Scenario: Decisions recorded

- **WHEN** the phase is recorded
- **THEN** the ledger states: public deployment stays deferred with the D1 readiness gaps unchanged; independent gold review is not introduced yet; the model capability boundary is accepted and documented.

### Requirement: P16-02 Independent review protocol prepared honestly

An independent review protocol document SHALL define the reviewer inputs (locked datasets, gold answers, contract bindings, corpus), the review procedure, and acceptance criteria, and SHALL state explicitly that no independent review has been performed and no reviewer is secured yet.

#### Scenario: Protocol ready without false claims

- **WHEN** a reader opens the protocol document
- **THEN** it lists the exact artifacts a reviewer needs, the procedure and acceptance criteria, and the current status as prepared-but-not-performed.

### Requirement: P16-03 Consolidated limitations with lift conditions

A limitations document SHALL consolidate the observed failure numbers (model output instability, repair-accepted and repair-invalid rates, small-sample and synthetic-only scope), explain how the design absorbs them safely, and record what lifting each boundary would require.

#### Scenario: Limits and lift conditions visible

- **WHEN** a reader opens the limitations document
- **THEN** the model boundary, sample limits, and local-only scope are stated with their measured numbers and the concrete conditions (boundary change, new locked data, preregistered gates) under which each could be lifted.
