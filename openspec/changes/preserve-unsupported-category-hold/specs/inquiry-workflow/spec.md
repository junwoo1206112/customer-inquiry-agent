## ADDED Requirements

### Requirement: Optional preservation of unsupported HOLD reason

The system SHALL default category conflict relaxation off. When enabled, it MAY combine a different-category subproposal only when its sole question is `UNSUPPORTED` with no selected or emitted citations and no action, while every supported component has one consistent category. The combined proposal SHALL have no action and pass through the existing server gate.

#### Scenario: Different-category unsupported question

- **WHEN** one valid supported component and one valid unsupported component have different categories
- **THEN** the combined proposal preserves the unsupported status and may reach `QUESTION_UNSUPPORTED` HOLD, with no approval or tool POST.

#### Scenario: Supported or uncertain category conflict

- **WHEN** different categories include two supported components or an uncertain component
- **THEN** composition fails closed without a ticket action.
