## ADDED Requirements

### Requirement: PI-01 A supported proposal requires an explicit ticket action

서버는 모든 서버 질문을 `SUPPORTED`로 판정한 제안에 유효한 `create_ticket` 명령 후보가 없으면 제안 단계에서 `NO_TICKET_ACTION`으로 `HOLD`해야 한다(MUST). 서버는 모델의 누락 명령을 자동으로 보충해서는 안 된다(MUST).

#### Scenario: All questions supported but action absent

- **WHEN** 모델이 모든 질문을 `SUPPORTED`로 표시하고 유효 인용·초안을 제공하지만 `ticket_action`은 `null`이면
- **THEN** 문의는 `HOLD`, 제안 게이트는 `HOLD`, 보류 이유는 `NO_TICKET_ACTION`이다. 승인 요청은 409이고 샌드박스 POST는 0건이다.

#### Scenario: Supported proposal with valid action

- **WHEN** 같은 제안이 허용된 `create_ticket` 명령과 유효 인자를 포함하면
- **THEN** 기존 질문·인용·적용 조건·정책 검사를 모두 통과한 경우에만 `PROPOSED`가 되고, 사람 승인 뒤에만 실행할 수 있다.

#### Scenario: Unsupported or uncertain question

- **WHEN** 한 질문이라도 `UNSUPPORTED` 또는 `UNCERTAIN`이고 명령이 `null`이면
- **THEN** 기존 질문 상태 보류 이유로 `HOLD`하며 `NO_TICKET_ACTION`을 중복 추가하지 않는다. 승인·POST는 0건이다.

### Requirement: PI-02 Separate state integrity from model quality

검증은 결정론적 계약 테스트와 실제 모델 개발셋 관찰을 구분해야 하며(SHALL), 기존 공개 holdout의 수치를 새 코드의 성과로 재사용해서는 안 된다(MUST).

#### Scenario: Post-change reporting

- **WHEN** 변경 후 증거를 작성하면
- **THEN** 명령 누락으로 HOLD된 수와 정상 제안 결과를 분모와 함께 보고하고, 실제 모델 성공률 개선을 주장하려면 새로운 잠긴 평가셋의 별도 실행을 요구한다.

#### Scenario: Ticket success display matches run summary

- **WHEN** 실제 모델 평가 요약에 `tool_execution.success_rate`와 실행 기대·성공 건수가 저장되면
- **THEN** 사람이 읽는 보고서에도 같은 성공률을 표시해야 한다. 분모가 0일 때만 `N/A`로 표시한다.
