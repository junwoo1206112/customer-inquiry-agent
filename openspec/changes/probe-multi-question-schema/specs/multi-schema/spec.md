## ADDED Requirements

### Requirement: MS-01 Probe one bounded schema intervention

합성 dev-021의 기존 질문별 검색 입력에 `format` JSON Schema만 바꾼 직접 Ollama 단회 요청을 해야 한다(MUST). 45초 read 제한과 원문 출력 비저장·SHA 기록을 지켜야 한다(MUST).

#### Scenario: Structured response arrives
- **WHEN** 모델이 응답한다.
- **THEN** 완전 JSON·스키마 적합성·종료 이유와 경계 시간만 저장한다.

### Requirement: MS-02 Stop on incomplete result

완전·스키마 적합 응답이 없으면 반복을 중단해야 한다(MUST). 결과와 무관하게 제품 게이트 짝 평가 전 P9/기본값 승급은 금지해야 한다(MUST).

#### Scenario: Schema probe fails
- **WHEN** timeout, 파싱 실패 또는 스키마 부적합이 발생한다.
- **THEN** 실패 분모를 기록하고 P9 보류를 유지한다.
