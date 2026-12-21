## ADDED Requirements

### Requirement: GC-01 Development-only in-memory controls

진단은 선택한 합성 개발 사례의 실제 제품 제안에 대해서만 SHALL 실행된다. 원본 제안·제품 게이트·승인·도구 요청을 변형해서는 안 된다(MUST). 스키마 실패나 timeout의 미관측 제안은 재구성하지 않는다(MUST).

#### Scenario: Unavailable parsed payload

- **WHEN** 모델 호출이 timeout 또는 스키마 실패로 끝나면
- **THEN** 반사실 결과를 unavailable로 기록하고 임의의 가상 통과를 만들지 않는다.

### Requirement: GC-02 One-factor and combined gate replay

진단은 무효 인용 제거, 내용 없는 중립 초안, 두 통제의 조합을 원본에서 각각 복제해 동일 검색 스냅샷/코퍼스로 서버 게이트를 재평가해야 한다(MUST). 원본의 재평가 결과가 실제 게이트와 다르면 중단해야 한다(MUST).

#### Scenario: Overlapping failures

- **WHEN** 원본에 무효 인용과 초안 근거 불일치가 함께 있으면
- **THEN** 각각의 통제와 조합의 사유를 분리해 기록하며, 가상 PASS를 실제 답변 성공으로 계산하지 않는다.

### Requirement: GC-03 Bounded evidence and P9 stop condition

결과는 고정 코드/상태/개수만 보존하고 원문·초안·인용문·reason message·비밀을 저장하지 않아야 한다(MUST). 반복 분모·manifest SHA·검색 gold·원래 HOLD/승인/POST/티켓을 분리해야 한다(MUST). 단일 정답 개선 대상이 입증되지 않으면 P9를 보류한다(MUST).

#### Scenario: Neutral control passes gate

- **WHEN** 내용 없는 중립 초안 또는 조합이 PASS를 반환하면
- **THEN** 게이트 검사 경계의 진단 결과로만 표시하고 제품 품질 승급에 사용하지 않는다.
