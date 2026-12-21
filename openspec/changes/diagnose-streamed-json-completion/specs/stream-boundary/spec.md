## ADDED Requirements

### Requirement: SB-01 Observe bounded streaming completion

진단은 합성 dev-021·고정 검색 스냅샷·로컬 Ollama만 사용하고 45초 wall/read·64KiB 메모리 제한을 지켜야 한다(MUST). 첫 이벤트·첫 내용·JSON 완결·서버 완료를 별도 시각으로 기록해야 한다(MUST).

#### Scenario: Model streams a complete object
- **WHEN** 콘텐츠 조각을 받는다.
- **THEN** 원문은 메모리에서만 조립하고 완전 JSON 객체의 최초 시각과 최종 서버 상태를 별도로 기록한다.

### Requirement: SB-02 Keep diagnostic outside promotion

부분 JSON·미완결·timeout은 제품 성공으로 세지 않아야 한다(MUST). 완전 객체가 있어도 별도 사전 제품 짝 평가 전에는 P9 후보·기본값을 바꾸지 않아야 한다(MUST).

#### Scenario: No complete object in limit
- **WHEN** 45초 안에 완전 객체가 없다.
- **THEN** 이번 가설의 추가 반복을 중단하고 P9 보류·원인 미확정을 기록한다.
