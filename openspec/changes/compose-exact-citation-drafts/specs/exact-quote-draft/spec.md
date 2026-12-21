## ADDED Requirements

### Requirement: EQ-01 Use only model-selected exact citations

기본 off 후보는 지원된 질문의 모델 `citation_ids`에 해당하는 quote를 원문 그대로 초안 세그먼트로 사용해야 한다(MUST). 인용 ID 누락/중복/미정의 또는 길이 초과는 HOLD해야 한다(MUST). 기존 게이트의 원문·위치·적용성·민감 주장 검사를 건너뛰어서는 안 된다(MUST).

#### Scenario: Model cites an inapplicable section
- **WHEN** 모델이 유효한 문자열이지만 해당 질문에 적용되지 않는 인용을 선택한다.
- **THEN** 초안은 승인 가능한 답변이 되지 않고 기존 게이트가 HOLD한다.

### Requirement: EQ-02 Require paired development safety and quality

같은 조건의 3쌍에서 두 사례 각각 후보 2/3 완결·질문 gold 2/2·후보 p95<120초·승인/POST/티켓 0을 확인해야 한다(MUST). 충족 전 P9·새 승급 holdout·기본값 변경은 보류해야 한다(MUST).

#### Scenario: One case remains held
- **WHEN** dev-023 후보가 여전히 초안 또는 인용 게이트에서 HOLD한다.
- **THEN** dev-021의 성공을 합쳐 승급하지 않는다.
