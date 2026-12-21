## ADDED Requirements

### Requirement: GD-01 Record bounded evaluation-only cause metadata

실제 로컬 모델 개발 평가의 사례 행은 모델 명령 존재 여부와 초안 게이트의 고정 종류를 원문 없이 기록해야 한다(SHALL). 기존 제품 제안·게이트·승인/POST 동작을 변경해서는 안 된다(MUST). 응답 미완료·스키마 실패와 과거 저장 행의 미관측 필드는 추정하지 않아야 한다(MUST).

#### Scenario: Invalid or unknown reason

- **WHEN** 게이트 사유가 허용한 고정 문구/종류가 아니면
- **THEN** 내용 문자열을 저장하지 않고 unknown 또는 미관측으로 표시한다.

### Requirement: GD-02 Separate gate validity from question gold match

진단은 검색 노출, 모델 선택 인용의 게이트 적용성, 질문별 gold 적합성, 초안·명령 사유를 각각 구분해야 한다(MUST). 결정론적 합성 게이트 반례와 실제 모델 개발 반복의 분모를 합쳐서는 안 된다(MUST).

#### Scenario: Full retrieval exposure still holds

- **WHEN** 질문별 gold가 top 3에 전부 노출됐지만 모델 인용/초안이 HOLD되면
- **THEN** 검색 누락을 그 호출의 단독 원인으로 표시하지 않는다.

### Requirement: GD-03 Preserve locked development and safety evidence

dev-021/023 실제 모델 반복은 코드 SHA·모델 digest·프롬프트/코퍼스·자료 SHA·동일 옵션·실행 순서, HOLD/승인/POST/티켓 관계를 보존해야 한다(MUST). 단일 개선 대상이 입증되지 않으면 P9 후보는 보류해야 한다(MUST).

#### Scenario: Overlapping causes remain

- **WHEN** 검색 누락과 모델/게이트 실패가 중첩되거나 반복 결과가 달라지면
- **THEN** 사례별 중첩 사유와 변동성을 기록하고 기본값·새 holdout 승급을 수행하지 않는다.
