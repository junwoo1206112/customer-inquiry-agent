## ADDED Requirements

### Requirement: FQ-01 Optional focused retrieval is bounded and traceable

시스템은 기본적으로 기존 전체 문의 top 3 검색을 유지해야 한다(SHALL). 명시적으로 켜진 후보에서만 서버 분절 질문별 최상위 섹션을 중복 없이 최대 3개 선택하고 연속 참조 번호와 저장 snapshot으로 검증해야 한다(MUST).

#### Scenario: One to three questions have search results

- **WHEN** `FOCUSED_RETRIEVAL=1`이고 서버 질문이 1~3개이며 각 질문의 top 1 결과가 있으면
- **THEN** 질문 순서로 중복 섹션을 제거하고 `D1..DN`을 부여해 모델·게이트·저장에 같은 문서 목록을 사용한다.

#### Scenario: Missing question result or too many questions

- **WHEN** 질문 중 하나의 검색 결과가 없거나 질문이 4개 이상이면
- **THEN** 기존 전체 문의 top 3 검색을 사용하고 해당 fallback을 run/제안 증거에서 구분할 수 있다.

#### Scenario: Default off and unchanged gate

- **WHEN** 후보가 꺼져 있거나 모델이 부적합 인용·근거 없는 초안·명령 누락을 반환하면
- **THEN** 기존 검색 및 서버 HOLD/승인 차단 규칙을 그대로 적용하고 티켓 POST는 0건이다.

### Requirement: FQ-02 New holdout governs promotion

후보는 기존 공개 평가셋과 분리한 새 합성 holdout에서 사전 잠긴 기준으로 평가해야 한다(MUST). 검색 노출과 모델 선택 인용을 다른 분모로 보고하고, 안전·성공·지연 기준이 하나라도 미달하면 기본 off를 유지해야 한다(SHALL).

#### Scenario: Paired model run

- **WHEN** 기준선과 후보를 같은 holdout·모델 digest·코드·프롬프트·문서·장치·seed로 각 한 번 평가하면
- **THEN** manifest와 감사 행을 검산하고 짝 전이, 티켓 성공, 정답 HOLD, 모델 인용 적합성, 검색 노출, 타임아웃, p95를 보고한다.

#### Scenario: Candidate misses any gate

- **WHEN** 순성공 증가·정답 HOLD·안전·인용/검색 노출·타임아웃·지연 기준 중 하나라도 미달하면
- **THEN** 승급하지 않고 사례별 원시 증거와 실패 사유를 남긴다.
