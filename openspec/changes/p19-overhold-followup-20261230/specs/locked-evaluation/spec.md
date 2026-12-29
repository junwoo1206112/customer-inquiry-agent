## ADDED Requirements

### Requirement: Distinguish observed failures from hypotheses
The evaluation record SHALL distinguish a valid-schema contract-status mismatch from an invalid composition after category mismatch. It SHALL cite both original runs and SHALL NOT infer unrecorded model internals.

#### Scenario: two over-HOLD cases are reported

- **WHEN** P19 cases 002 and 003 are summarized
- **THEN** 002 is recorded as a valid-schema support-status mismatch and 003 as a failed category-mismatch repair, with both run files cited.

### Requirement: Gate any new candidate evaluation
Any candidate SHALL use a newly locked, non-overlapping dataset and recorded code, corpus, contract and model versions before the first model call. Safety failures SHALL reject the candidate. The existing P19 and P14.1 counts SHALL remain separate.

#### Scenario: no fresh evaluation dataset is available

- **WHEN** a candidate is proposed without a new locked dataset
- **THEN** no new model score or product-default promotion is reported.
