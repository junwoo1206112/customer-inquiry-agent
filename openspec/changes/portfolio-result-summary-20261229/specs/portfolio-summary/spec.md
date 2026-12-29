## ADDED Requirements

### Requirement: current portfolio summary precedes phase history

The README SHALL show the current local workflow, enabled contract and repair defaults, self-authored synthetic P14.1 completion and safety results, and the three residual failure cases before historical phase notes. The video SHALL be called a local recording.

#### Scenario: Recruiter reads the first screen

- **WHEN** the README is opened without scrolling through the phase log
- **THEN** the reader can identify the current implementation, 3/8 case completion, 4/4 gold HOLD ticket prevention, and local-only evaluation scope.

### Requirement: historical decisions do not imply current defaults

Past default-off decisions SHALL be explicitly marked as the status at that phase. They SHALL NOT override the current default-on statement.

#### Scenario: Reader scans prior experiment notes

- **WHEN** they encounter P13 or P14.1's former default-off language
- **THEN** they can tell it was the decision at that time and see the later P15/P14.2 promotion.

