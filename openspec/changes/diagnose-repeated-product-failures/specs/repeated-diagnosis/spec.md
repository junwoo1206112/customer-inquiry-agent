## ADDED Requirements

### Requirement: RD-01 Locked development data

P8.2는 결과 확인 전에 P8의 3건과 새 합성 복수 질문 2건을 개발 전용 manifest·LF SHA·질문별 정답/근거와 함께 잠가야 한다(MUST). 공개 holdout을 후보 선택에 사용해서는 안 된다(MUST).

#### Scenario: Validate new dataset

- **WHEN** 잠긴 자료를 검증하면
- **THEN** 5개 개발 ID, 빈 holdout, 합성 표지, 질문 분절·근거와 SHA가 일치한다.

### Requirement: RD-02 Repeated product observations

동일한 코드·모델 digest·프롬프트/코퍼스·seed·temperature·장치·후보 off에서 5건을 각각 최소 3회 순차 실행해야 한다(SHALL). 원시 행은 제품 단계·검색·게이트·HOLD·승인/POST·티켓과 분모를 유지해야 한다(MUST).

#### Scenario: Three product repetitions

- **WHEN** 고정 환경에서 제품 run 3개를 완료하면
- **THEN** 15개의 사례 관측과 잠긴 manifest, 단계/오류·게이트/안전 감사가 검산된다.

### Requirement: RD-03 Conservative cause decision

다른 독립 실패가 재현되거나 chat read 내부 위치가 미확정이면 단일 개선 대상을 확정해서는 안 된다(MUST). P9는 원인 확인 전 보류해야 한다(MUST).

#### Scenario: Timeout and gate failure coexist

- **WHEN** chat read timeout과 응답 후 인용/초안 게이트 실패가 모두 반복되면
- **THEN** 두 현상을 별도로 보고하고 P9 후보를 선택하지 않는다.
