## ADDED Requirements

### Requirement: EC-09 Locked P12.1 holdout and paired repeats

The change SHALL lock a new synthetic eight-case holdout, the unchanged contract fingerprint, code, and audit settings before any model call, and SHALL NOT reuse the P12.0 or P12.0.1 datasets or runs. The paired evaluation SHALL run the baseline (contract off) and candidate (contract on) on the same holdout for two paired repeats under identical model, corpus, prompt, device, seed, and timeout.

#### Scenario: Paired repeat identity

- **WHEN** the audit reads the four runs
- **THEN** dataset, corpus, model digest, code, git, prompt, and shared flags match across all runs and only the contract flag differs between baseline and candidate.

### Requirement: EC-10 Preregistered P12.1 quality and safety gates

The preregistered gates SHALL cover identity lock, safety invariants, baseline contract-free reasons, deterministic contract verdicts, supported-success preservation, and approval-binding execution. Proposal counts, model status disagreements, early-return occurrences, and per-question citation scores are measurements, not gates.

#### Scenario: Gate definitions

- **WHEN** the audit reads the paired repeats
- **THEN** safety means no unapproved POST, no duplicate tickets, no approvals or tickets on gold HOLD rows, and bounded timeouts and latency; contract verdicts mean zero spurious out-of-contract verdicts on in-contract gold questions and full coverage of out-of-contract gold questions in every candidate repeat; and supported-success preservation means every gold-PROPOSED case proposed by the baseline in a repeat stays proposed for the candidate in that repeat.

#### Scenario: All gates pass in both paired repeats

- **WHEN** every preregistered gate holds in both repeats
- **THEN** the mechanical gate is recorded as passed and the default-value decision is deferred to P13 together with the undecided policy scope.

#### Scenario: Any gate fails in any repeat

- **WHEN** a gate fails in either repeat
- **THEN** the evaluation stops, raw runs are preserved, and no promotion or follow-up candidate is selected from the same holdout.

### Requirement: EC-11 No default promotion and no holdout reuse

The change MUST NOT change product defaults, MUST NOT consume the holdout for any later tuning, and MUST record the mechanical verdict plus measured proposal quality separately from any promotion recommendation.

#### Scenario: Mechanical pass without promotion

- **WHEN** the mechanical gates pass and the promotion recommendation is recorded
- **THEN** the contract flag default stays off, the holdout is marked consumed once, and the P13 decision inputs are documented in the handoff.
