## ADDED Requirements

### Requirement: PORT-01 Evidence context is visible

Public portfolio and README descriptions SHALL distinguish fixture demonstration, dated pre-hardening model results, and the latest separate synthetic holdout result. They MUST NOT interpret different datasets as a performance trend or claim real customer outcomes.

#### Scenario: Visitor opens the project card

- **WHEN** the public project card is rendered
- **THEN** it links the latest model evidence and labels the video as fixture, the system as local-only, and the model figures as separate synthetic evaluations.

### Requirement: PORT-02 Reproduction and local limits are explicit

The handoff SHALL give P7 commands that compare the new output paths they create. It SHALL state recognized-pattern PII screening and loopback sandbox trust limits. A mechanical evaluation gate MUST NOT be presented as automatic default promotion.

#### Scenario: Re-run P7 after cloning the repository

- **WHEN** the stored final evidence paths already exist
- **THEN** the instructions select new output paths and pass those paths to the comparator, leaving stored evidence intact.

### Requirement: PORT-03 Portfolio closure follows publication evidence

The portfolio handoff SHALL distinguish a prepared draft PR from a deployed public card and SHALL record the merged commit, Pages deployment, and observed public rendering before closing publication tasks.

#### Scenario: Draft PR is still open

- **WHEN** the site change is unmerged or public rendering has not been checked
- **THEN** the release tasks remain open and the handoff identifies the exact remaining phase and required evidence.
