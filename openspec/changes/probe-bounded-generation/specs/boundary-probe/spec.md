## ADDED Requirements

### Requirement: BG-01 Bound one synthetic generation probe

P8.10의 첫 요청은 합성 dev-021·P8.9 질문별 검색·기본 프롬프트/형식·로컬 Ollama를 사용하고 출력 상한 `num_predict=768`과 45초 read 제한을 사전 고정해야 한다(MUST). 민감 원문·모델 출력 원문은 진단 증거로 저장하지 않아야 한다(MUST).

#### Scenario: Bounded response is measured
- **WHEN** 진단 요청을 실행한다.
- **THEN** 응답 여부·시간·종료 사유·출력 토큰 수·JSON 파싱 여부만 기록한다.

### Requirement: BG-02 Preserve P9 block

한 번의 진단은 제품 짝 평가 또는 P9 승급으로 해석해서는 안 된다(MUST). 45초 내 완전 JSON 실패 시 이번 가설 반복을 중단해야 한다(MUST).

#### Scenario: Probe fails or succeeds
- **WHEN** 응답이 없거나 JSON이 불완전하거나 응답이 완전하다.
- **THEN** 각각 중단 또는 다음 사전 등록 실험을 설계하고 P9·기본값은 유지한다.
