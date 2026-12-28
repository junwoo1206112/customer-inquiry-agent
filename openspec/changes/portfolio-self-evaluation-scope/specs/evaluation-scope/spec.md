## ADDED Requirements

### Requirement: Portfolio evidence MUST disclose self evaluation
The project SHALL describe P14.1 gold and runs as author-created synthetic evaluation without independent human validation, and SHALL NOT present them as customer outcomes.

#### Scenario: No outside reviewer is available
Given no outside reviewer, when portfolio evidence is published, then the existing P14.1 results remain attributable to self evaluation and portfolio submission is not blocked.

### Requirement: Review-first P150 MUST remain unconsumed
The generic model evaluator SHALL refuse the original P150 holdout and simple copied or renamed variants identified by fixed hash or P150 row IDs.

#### Scenario: P150 manifest is renamed
Given a copied P150 directory with a different manifest version, when the generic evaluator starts, then it rejects the dataset before a model call.
