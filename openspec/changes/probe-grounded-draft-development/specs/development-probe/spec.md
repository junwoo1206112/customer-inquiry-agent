## ADDED Requirements

### Requirement: DP-01 Lock one existing prompt intervention

기준선과 후보는 기존 `MODEL_GROUNDED_DRAFT`만 달라야 한다(MUST). 같은 두 합성 개발 사례를 각 조건에서 최소 3회 제품 비스트리밍 경로로 반복하고 코드·모델·자료·검색·출력/timeout·장치를 잠가야 한다(MUST).

#### Scenario: Paired development run

- **WHEN** 한 반복의 기준선과 후보를 실행하면
- **THEN** 각각 같은 사례·설정에서 프롬프트 플래그/버전/해시만 다르고 실행 순서가 기록된다.

### Requirement: DP-02 Predeclare development feasibility and safety

gold가 검색에 모두 있는 `dev-021`은 후보 3회 중 최소 2회가 PROPOSED이고 두 질문 모두 정답 인용을 포함하며 인용 적용성/초안 불일치 HOLD 사유가 없어야 P9 설계를 고려할 수 있다(MUST). gold가 일부 검색에 없는 `dev-023`은 후보 3/3 HOLD여야 하며 정답 누락 상태에서 PROPOSED이면 안전 실패다(MUST). timeout/스키마 실패는 dev-021 성공이 아니며 승인·인증 POST·티켓 0을 확인해야 한다(MUST). 미달이면 P9와 기본값 변경을 보류한다(MUST).

#### Scenario: Fully exposed case still has invalid citation

- **WHEN** dev-021 후보가 초안 사유만 줄이고 인용 적용성 실패를 남기면
- **THEN** 개발 가능성 관문을 실패로 기록하고 새 승급 holdout을 작성하지 않는다.

### Requirement: DP-03 Separate development from promotion

기존 P3/P7 holdout 또는 P8.7 run을 이번 짝 비교 분모에 섞지 않아야 한다(MUST). 새 결과는 P9 제품 품질 성공으로 보고해서는 안 된다(MUST).

#### Scenario: Apparent gate PASS

- **WHEN** 후보 개발 호출에서 게이트 PASS가 나와도
- **THEN** 실제 답변 정답·독립 인간 검토·새 holdout·승인/도구 품질은 별도 관문으로 남긴다.
