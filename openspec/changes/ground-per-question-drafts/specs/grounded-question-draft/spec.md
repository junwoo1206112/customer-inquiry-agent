## ADDED Requirements

### Requirement: GQ-01 Isolate the grounded draft instruction

두 조건은 질문별 생성·집중 검색·서버 결합·게이트·모델/자료/장치/timeout이 같고 기존 근거 초안 지시 플래그·프롬프트 버전/해시만 달라야 한다(MUST). 각 사례 조건별 최소 3회 실제 제품 호출을 해야 한다(MUST).

#### Scenario: A subcall stalls or fails
- **WHEN** 후보의 질문별 하위 호출이 timeout·잘못된 JSON을 반환한다.
- **THEN** 제품은 HOLD하고 이를 초안 품질 성공으로 세지 않는다.

### Requirement: GQ-02 Require simultaneous content and safety gates

두 사례 각각 후보 2/3 완결·질문 gold 2/2·후보 p95<120초와 승인/POST/티켓 0을 함께 만족해야 P9 설계를 시작할 수 있다(MUST). 미달 시 기본 off·P9 보류를 유지해야 한다(MUST).

#### Scenario: One case remains held
- **WHEN** dev-023이 초안 불일치로 2/3 완결에 미달한다.
- **THEN** 다른 사례의 성공을 합쳐 승급하지 않는다.
