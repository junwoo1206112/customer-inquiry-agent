## ADDED Requirements

### Requirement: PQ-01 Bound independent question responses

합성 dev-021의 질문 2건을 순차 독립 호출하고 각 질문에 해당 집중 검색 top1·기존 단일 질문 스키마를 사용해야 한다(MUST). 각 read 제한 45초와 원문 비저장을 지켜야 한다(MUST).

#### Scenario: First response completes
- **WHEN** 첫 질문의 완전 스키마 응답을 받는다.
- **THEN** 두 번째 질문을 호출하고 각 호출의 경계 메타데이터만 기록한다.

### Requirement: PQ-02 Stop without product promotion

어느 질문이든 timeout·불완전·스키마 부적합이면 다음 호출/반복을 중단해야 한다(MUST). 둘 다 완결돼도 서버 결합·안전 게이트 실측 전에는 제품 답변 또는 P9 후보로 세지 않아야 한다(MUST).

#### Scenario: A question fails
- **WHEN** 두 질문 중 하나가 완결하지 않는다.
- **THEN** 실패 분모와 P9 보류를 기록하고 제품 결합을 시작하지 않는다.
