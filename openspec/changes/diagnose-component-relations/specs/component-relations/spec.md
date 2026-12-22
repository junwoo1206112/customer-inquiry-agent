## ADDED Requirements

### Requirement: CR-01 Content-free component observations

질문별 구성 진단은 기본 off이고 켰을 때만 모든 검증 가능한 하위 제안의 상태·명령·범주·근거 관계를 고정 enum으로 기록해야 한다(MUST). 모델 원문·질문·인용·범주 이름·예외·요약을 진단 필드에 기록해서는 안 된다(MUST). 관측은 기존 결합·게이트·HOLD·승인·도구 실행을 변경해서는 안 된다(SHALL).

#### Scenario: First error masks a later component

- **WHEN** 첫 하위 제안의 명령이 없고 두 번째 하위 제안의 category가 다르면
- **THEN** 공개 결과는 기존 `MODEL_INVALID_JSON` HOLD이며 진단 on에서는 첫 실패 단계와 검증 가능한 두 구성요소의 고정 관계를 모두 기록한다.

#### Scenario: Invalid metadata

- **WHEN** 구성요소 사실에 허용하지 않은 문자열 또는 인덱스가 들어오면
- **THEN** 이벤트는 고정 허용 목록/최대 3개로 축소하고 원문을 저장하지 않는다.

### Requirement: CR-02 Fresh repeated diagnosis before correction

새 합성 개발 5건을 사례별 3회 실제 모델 제품 경로에서 반복하고 동일 provenance·질문별 정답·HOLD 사유·안전 이벤트를 원시 자료에서 대조해야 한다(MUST). P9 holdout을 튜닝이나 승급 분모로 재사용해서는 안 된다(MUST).

#### Scenario: Independent faults remain

- **WHEN** 반복 관측에서 서로 다른 명령/범주/미지원 판별 결함이 남거나 안전 중단 조건이 발생하면
- **THEN** P11 단일 수정 대상을 확정하지 않고 기본 off를 유지한다.
