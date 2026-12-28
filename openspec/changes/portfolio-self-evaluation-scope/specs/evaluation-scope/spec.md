## ADDED Requirements

### Requirement: Portfolio evidence MUST disclose self evaluation
The project SHALL describe P14.1 gold and runs as author-created synthetic evaluation without independent human validation, and SHALL NOT present them as customer outcomes.

#### Scenario: No outside reviewer is available
- **GIVEN** no outside reviewer is available
- **WHEN** portfolio evidence is published
- **THEN** existing P14.1 results remain labeled as self evaluation and portfolio submission is not blocked

### Requirement: Review-first P150 MUST remain unconsumed
The generic model evaluator SHALL refuse the original P150 holdout and simple copied or renamed variants identified by fixed hash or P150 row IDs.

#### Scenario: P150 manifest is renamed
- **GIVEN** a copied P150 directory with a different manifest version
- **WHEN** the generic evaluator starts
- **THEN** it rejects the dataset before a model call
