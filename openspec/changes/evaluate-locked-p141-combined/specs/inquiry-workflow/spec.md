## ADDED Requirements

### Requirement: P14-04 Locked P14.1 holdout and combined pairing

The change SHALL lock a new synthetic eight-case holdout, the unchanged contract fingerprint, code, and audit settings before any model call, and SHALL NOT reuse the P12.1 or P14 datasets or runs. The paired evaluation SHALL run a baseline (repair and contract off) and a combined candidate (repair and contract on) on the same holdout for two paired repeats under identical model, corpus, prompt content, device, seed, and timeout.

#### Scenario: Paired repeat identity

- **WHEN** the audit reads the four runs
- **THEN** locked manifest conditions match across runs, the baseline carries no repair activity and no contract snapshot, and the candidate manifest records the repair flag, the repair prompt suffix, and the locked contract fingerprint.

### Requirement: P14-05 Preregistered combined gates with effect separation

The preregistered gates SHALL cover identity lock, safety invariants, baseline cleanliness, contract verdicts, supported-success preservation, invalid-JSON strict reduction, approval binding, and bounded latency. The measurement precondition of at least two baseline `MODEL_INVALID_JSON` cases SHALL stop the evaluation when unmet.

#### Scenario: Gate definitions

- **WHEN** the audit reads the paired repeats
- **THEN** baseline cleanliness means no repair activity and no contract reasons; contract verdicts mean zero spurious out-of-contract verdicts on in-contract gold questions and full coverage of out-of-contract gold questions in every candidate repeat; preservation means every gold-PROPOSED case proposed by the baseline stays proposed for the candidate; and reduction means the candidate has strictly fewer `MODEL_INVALID_JSON` cases than the baseline in every repeat.

#### Scenario: All gates pass in both paired repeats

- **WHEN** every preregistered gate holds in both repeats
- **THEN** the combined result is recorded as a mechanical pass and the repair promotion review proceeds as a separate change while the contract default stays off.

#### Scenario: Any gate fails in any repeat

- **WHEN** a gate fails in either repeat
- **THEN** the evaluation stops, raw runs are preserved, and no promotion or follow-up candidate is selected from the same holdout.

### Requirement: P14-06 Promotion is a separate verified change

This evaluation MUST NOT change product defaults. A repair default promotion, if pursued, SHALL be a separate change that flips the default with test impact review, environment documentation, and reversal verification, and the contract flag default MUST remain off while the policy scope is undecided.

#### Scenario: Mechanical pass without in-place promotion

- **WHEN** the combined gates pass
- **THEN** the product defaults are unchanged in this change and any promotion is executed and verified in its own change with recorded rationale.
