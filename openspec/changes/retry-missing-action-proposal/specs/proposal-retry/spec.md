## ADDED Requirements

### Requirement: PR-01 One bounded full reproposal for an actionless proposal

시스템은 첫 제안의 유일한 게이트 이유가 `NO_TICKET_ACTION`이고 로컬 재제안 설정이 켜졌을 때에만 같은 서버 질문·검색 스냅샷으로 모델에 완전한 새 제안을 최대 1회 재요청해야 한다(MUST). 첫·두 번째 출력의 필드를 합치거나 서버가 명령을 만들어서는 안 된다(MUST).

#### Scenario: Valid second proposal

- **WHEN** 첫 제안은 `NO_TICKET_ACTION`만으로 HOLD이고 두 번째 제안 전체가 질문·인용·정책·명령 게이트를 통과하면
- **THEN** 두 번째 응답만 새 제안으로 저장되며 상태는 `PROPOSED`다. 승인 전 샌드박스 POST는 0이고 이후 사람 승인과 기존 실행 검사를 요구한다.

#### Scenario: Other first failure

- **WHEN** 첫 제안에 인용 오류·질문 누락·정책 충돌·입력 지시·모델 오류 등 다른 보류 이유가 하나라도 있으면
- **THEN** 재호출 없이 기존 HOLD 결과를 저장한다.

#### Scenario: Second failure or timeout

- **WHEN** 재요청이 실패·시간 초과되거나 새 제안이 다시 게이트 HOLD이면
- **THEN** 최종 상태는 HOLD이고 승인·샌드박스 POST는 0이다. 재요청은 추가 반복하지 않는다.

### Requirement: PR-02 Reproposal provenance and paired quality gate

시스템은 기본값이 꺼진 재시도 설정, 프롬프트 버전·내용 SHA, 호출별 ID·모델 digest·오류·지연과 총 지연을 기록해야 한다(MUST). 실제 모델 품질 주장은 이전 holdout을 재사용하지 않는 새 잠긴 합성 holdout의 기준선·후보 짝 비교에서만 해야 한다(MUST).

#### Scenario: Audit and evaluation metadata

- **WHEN** 재제안을 시도하면
- **THEN** 두 호출의 메타데이터와 재시도 사유를 감사 이벤트·평가 산출물에 남기고 최종 제안 해시에는 최종 응답 전체만 반영한다.

#### Scenario: Promotion decision

- **WHEN** 새 holdout의 후보 결과가 준비되면
- **THEN** 기대 티켓 실행·GET 성공 분모, 정답 HOLD의 차단, 누락 이유·타임아웃·p50/p95 및 사례별 승패를 기준선과 나란히 기록하고 사전 승급 기준 미달 시 기본값을 켜지 않는다.
