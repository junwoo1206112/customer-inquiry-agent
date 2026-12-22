## ADDED Requirements

### Requirement: QA-12 Separate post-P9 diagnosis, correction, and promotion

P9의 `MODEL_INVALID_JSON`은 원인 증거 없이 형식 또는 결합의 단일 결함으로 확정해서는 안 된다(MUST). 새 개발 자료의 단계 판별, 확인된 한 원인의 기본 off 수정, 새 잠긴 holdout의 승급 평가를 분리해야 한다(SHALL). 정답 HOLD의 단순 오류 차단을 미지원 질문의 올바른 이유 판별로 세어서는 안 된다(MUST).

#### Scenario: A held case has only a generic model error
- **WHEN** 지원 문의 또는 정답 HOLD가 `MODEL_INVALID_JSON`으로 끝난다.
- **THEN** 원문·비밀 없는 경계 진단을 먼저 수행하고, 의미적 정답 판별·기본값 승급을 보류한다.

#### Scenario: A new candidate is ready for evaluation
- **WHEN** 확인된 단일 원인 수정 후보가 개발 관문을 통과한다.
- **THEN** P9와 분리된 새 합성 holdout 및 성공·정답 HOLD 사유·안전·지연 관문을 결과 전에 잠근다.

### Requirement: QA-11 Do not promote an ambiguous P8 diagnosis

P8.3 이후 품질 작업은 제품 HTTP 경계·Ollama 서버 경계·검색 노출·모델 인용/초안/명령·서버 게이트를 각각 분리해 관측해야 한다(SHALL). 실제 제품과 다른 스트리밍 프로브 또는 헤더 전 read timeout만으로 내부 생성 원인을 확정해서는 안 된다(MUST). 원인 미확정 시 P9 후보 승급은 보류해야 한다(MUST).

#### Scenario: Server timing cannot be correlated safely

- **WHEN** 같은 제품 호출의 서버 수락/완료 시각을 프롬프트·출력·비밀을 저장하지 않고 연결할 수 없으면
- **THEN** 관측 불가와 남은 가설을 기록하고 timeout 개선 대상을 확정하지 않는다.

#### Scenario: Retrieval and gate failures overlap

- **WHEN** 합성 개발 사례의 검색 gold 누락과 인용·초안·명령 게이트 실패가 중첩되면
- **THEN** 고정 합성 게이트 반례와 실제 모델 반복을 별도로 검증하고 과거 저장 행에 없는 세부 원인을 추정하지 않는다.

#### Scenario: P9 candidate prerequisite

- **WHEN** 한 개선 대상이 개발 증거에서 재현 가능하게 확인되면
- **THEN** 별도 변경에서 후보 한 가지·새 잠긴 holdout·수치 안전/성공/지연 게이트를 결과 전에 고정하며 진단 결과를 제품 품질 성공으로 환산하지 않는다.

### Requirement: QA-10 Gate post-P8 diagnosis before candidate work

P8에서 제품 타임아웃 단계와 단일 원인이 확정되지 않으면 계획은 제품 비스트리밍 단계 계측과 개발 사례 반복을 P9보다 먼저 요구해야 한다(MUST). 단계 계측은 원문·프롬프트·비밀 없이 수행해야 하며(SHALL), 스트리밍 첫 출력의 부재를 비스트리밍 생성 원인의 증명으로 사용해서는 안 된다(MUST). P9는 확인된 단일 원인과 결과 전 고정한 새 holdout·수치 게이트가 있을 때만 시작해야 한다(MUST).

#### Scenario: P8 leaves a mixed failure pattern

- **WHEN** 개발 반복에서 모델 타임아웃과 응답 후 게이트 HOLD가 함께 관찰되고 내부 단계가 미확정이면
- **THEN** P8.1 계측과 P8.2 독립 개발 반복·판정을 남은 작업으로 표시하고 P9 후보 구현·승급 평가를 보류한다.

#### Scenario: A single cause is demonstrated

- **WHEN** 같은 조건의 반복·단계 메타데이터가 한 개선 대상을 지지하면
- **THEN** 별도 P9 OpenSpec에서 한 후보와 안전·전체/복수 질문 성공·지연 수치 게이트 및 새 자료 SHA를 결과 전에 잠근다.

### Requirement: QA-08 Preserve post-P7 phase boundaries

후속 계획은 복수 질문 원인 진단과 새 후보의 품질 평가를 분리하고, 후보·수용 기준·새 평가셋을 실제 모델 결과 전에 고정해야 한다(SHALL). 이전 공개 holdout을 새 후보의 승급 자료로 사용해서는 안 된다(MUST).

#### Scenario: New quality phase starts

- **WHEN** P8 진단 뒤 P9 후보를 선정하면
- **THEN** 복수 질문 성공·전체 성공·정답 HOLD·승인/POST·중복·타임아웃·지연의 사전 게이트, 새 자료 SHA와 반복 변동의 분모를 별도 OpenSpec과 증거에 기록한다.

### Requirement: QA-09 Keep public execution conditional

정적 포트폴리오 게시와 공개 실행 서버는 별도 결정이어야 한다(MUST). 로컬 신뢰 경계 또는 공개 실행 범위를 넓힐 때 입력·조회 권한·샌드박스 호출·비밀·운영 경계를 별도 설계와 검증 없이 완료로 표시해서는 안 된다(MUST).

#### Scenario: Public runtime is requested

- **WHEN** 사용자가 실제 공개 실행 서버를 결정하면
- **THEN** 기존 로컬 합성 데모의 CI나 정적 Pages 게시만으로 준비 완료라고 하지 않고 새 OpenSpec·위협 모델·HTTP/운영 검증을 선행한다.

### Requirement: QA-07 P7 model wait evidence

시스템은 복수 질문의 모델 읽기 대기를 진단하고 기본 off 후보의 실제 지연·티켓 성공 비열화·HOLD/POST 안전을 새 합성 holdout에서 검증해야 한다(SHALL). HTTPX 읽기 제한을 전체 시간 보장으로 주장해서는 안 된다(MUST).

#### Scenario: Wait candidate audit

- **WHEN** 읽기 제한 후보를 짝 평가하면
- **THEN** 사례별 실효 제한·모델 경과·타임아웃·승인/POST/티켓 관계를 검산하고 기준 미달 시 기본 off를 유지한다.

### Requirement: QA-06 P6 model output contract audit

시스템은 모델 출력 형식 후보를 기본 off로 두고 실제 제안 스키마·검색 ref와 일치하도록 검증해야 한다(SHALL). 새로운 합성 holdout에서 같은 코드·모델 조건으로 짝 평가하고 안전·성공·지연 기준 미달 시 승급해서는 안 된다(MUST).

#### Scenario: Single-question schema candidate

- **WHEN** 단일 질문의 구조화 응답 후보를 평가하면
- **THEN** 사용한 schema/JSON 모드와 해시, 서버 게이트·HOLD·승인·POST 결과를 사례별로 기록하고 기존 공개 holdout을 승급 분모로 사용하지 않는다.

### Requirement: QA-01 Preserve safety before quality promotion

후속 구현은 근거로 뒷받침되지 않는 초안과 티켓 응답 불일치를 승인·실행 성공으로 확정하지 않아야 한다(MUST). 동시 재조정은 최종 상태를 일관되게 유지해야 한다(MUST).

#### Scenario: Unsupported claim in a supported topic

- **WHEN** 배송 근거는 유효하지만 초안에 근거 없는 금액·기한 또는 결제 요구가 포함되면
- **THEN** 제안은 HOLD이고 승인과 샌드박스 POST는 0건이어야 한다.

#### Scenario: Supported claim copied from evidence

- **WHEN** 초안의 금액·기간·절차가 질문에 적용되는 인용 원문에 실제로 있으면
- **THEN** 그 표현만을 이유로 HOLD하지 않으며 다른 모든 게이트·승인 조건을 그대로 적용한다.

#### Scenario: Ticket response identity mismatch

- **WHEN** POST/by-key 결과의 티켓과 후속 GET 티켓의 ID·키·문의·승인된 인자가 다르면
- **THEN** 실행을 성공으로 확정하지 않고 `EXECUTION_UNCERTAIN`에 보존하며 추가 POST를 하지 않는다.

#### Scenario: Missing ticket identity field

- **WHEN** 성공 HTTP 응답에 티켓 ID는 있으나 키·문의·인자·합성 표지 중 필수 검증 필드가 누락되면
- **THEN** 성공 확정을 보류하고 불일치 사유를 기록한다.

#### Scenario: Later live ticket read differs from verified ticket

- **WHEN** 실행 성공 뒤 UI용 티켓 GET 응답의 동일성 필드가 승인 인자 또는 저장된 티켓과 다르면
- **THEN** 불일치한 live 본문을 노출하지 않고 검증된 저장 티켓과 오류 코드를 반환한다.

#### Scenario: Reconciliation responses race

- **WHEN** 같은 실행의 재조정 조회가 성공과 404 순서로 엇갈려 완료되면
- **THEN** 확정된 티켓·상태가 뒤늦은 응답으로 덮이지 않고 상태 전이 이벤트가 중복되지 않는다.

### Requirement: QA-02 Make quality evidence internally checkable

후속 평가 도구는 사례별 기록과 요약 지표의 일치, 승인·POST·티켓의 관계, 데이터·코드·모델 출처를 검사해야 한다(MUST). 모델 품질은 이전 공개 holdout에 맞춰 재선택해서는 안 된다(MUST).

#### Scenario: Tampered paired run

- **WHEN** 요약 p95·성공 수·HOLD 수가 사례별 JSONL에서 재계산한 값과 다르면
- **THEN** 짝 비교는 승급 판정을 중단하고 불일치 필드를 보고한다.

#### Scenario: Incomplete or tampered case evidence

- **WHEN** 사례별 JSONL의 ID가 중복·누락되거나 성공·지연·HOLD·타임아웃·티켓 수 요약이 원본 사례와 다르면
- **THEN** 요약값을 승급 판단에 사용하지 않고 해당 필드를 명시해 실패한다.

#### Scenario: Auditable ticket safety counts

- **WHEN** 계약 또는 실제 모델 평가가 무승인 POST·중복 티켓 0을 보고하면
- **THEN** 승인 이벤트, HTTP POST 시도, 샌드박스 DB 티켓의 관계와 각각의 분모를 사례별 증거로 남기고 불일치는 평가를 실패시킨다.

#### Scenario: New model quality candidate

- **WHEN** 검색·모델·프롬프트 후보를 비교하면
- **THEN** 개발셋 진단 후 후보와 기준을 고정하고 Q2 holdout과 다른 새 잠긴 합성 평가셋에서 실제 모델·샌드박스 결과를 비교한다.

#### Scenario: Question-level retrieval and citation evaluation

- **WHEN** P3 검색 평가를 실행하면
- **THEN** 모델 실행 결과와 별도로 작성·잠근 질문별 정답 섹션에 대해 top 3 검색 recall의 분자·분모와 검색 후보 적합성의 분자·분모를 사례별로 남긴다. 검색 결과에 정답을 미리 요구해 recall을 부풀리지 않는다.
- **THEN** 새 holdout의 실제 모델이 질문별로 선택한 인용은 질문별 정답 섹션과 별도 대조해 인용 적합성의 분자·분모를 보고한다.

#### Scenario: Preregistered grounded-draft candidate

- **WHEN** 개발셋의 초안 근거 실패를 겨냥한 프롬프트 후보를 시험하면
- **THEN** 서버 게이트·승인·도구 경계는 동일하게 유지하고 기본 off인 후보와 기준선을 같은 코드·모델 digest·문서·새 잠긴 합성 holdout에서 각 1회 비교한다. 결과를 본 뒤 기준이나 데이터는 바꾸지 않는다.

#### Scenario: Quality candidate does not meet gate

- **WHEN** 후보가 사전 고정한 성공·정답 HOLD·안전·타임아웃·지연 기준을 하나라도 충족하지 못하면
- **THEN** 후보는 기본값으로 승급되지 않고 원본 run·실패 사례·한계를 보존한다.

### Requirement: QA-03 Keep change and handoff coverage complete

CI는 저장소에 있는 모든 OpenSpec 변경의 필수 파일과 CLI strict 결과를 확인해야 한다(MUST). 현재 동작과 과거 평가의 설명은 구분되어야 한다(SHALL).

#### Scenario: New OpenSpec change

- **WHEN** 새 변경 디렉터리가 추가되면
- **THEN** 별도 수동 목록 수정 없이 해당 변경을 strict 검증하고 필수 파일 누락 시 CI가 실패한다.

#### Scenario: Handoff

- **WHEN** 다음 작업자가 README와 HANDOFF 상단을 읽으면
- **THEN** 로컬 전용 범위, Q2 기본 off·실측, 현재 보안·품질 미해결 사항과 다음 페이즈의 증거 기준을 구분할 수 있다.

### Requirement: QA-04 P4 local boundary and public readiness distinction

지원되는 로컬 실행 경로는 외부 바인딩 요청을 거절하고 Compose의 호스트 loopback 게시를 검사해야 한다(MUST). 공개 배포 준비의 미충족 항목과 실제 배포 상태를 구분해야 한다(SHALL).

#### Scenario: P4 local guard completed

- **WHEN** 네이티브 실행 주소와 최종 Compose 설정을 검증하면
- **THEN** 비loopback 요청은 시작 전 거부되고 호스트 게시 8000만 loopback이며 샌드박스 포트는 게시되지 않는다.

#### Scenario: Public readiness handoff

- **WHEN** 공개 배포를 검토하는 다음 작업자가 P4 증거를 읽으면
- **THEN** 인증·비밀·요청 제한·저장·네트워크·품질의 미충족 사항과 공개 서버 미배포 상태를 확인할 수 있다.

### Requirement: QA-05 P5 search candidate uses fresh evidence

P5 검색 후보는 기본 off 상태에서 새 합성 holdout의 검색 노출과 실제 모델 인용·티켓 성공을 분리 평가해야 한다(MUST). 기존 P3/Q2 holdout 결과만으로 승급해서는 안 된다(SHALL).

#### Scenario: New search experiment

- **WHEN** 질문별 top 1 후보를 시험하면
- **THEN** 같은 코드·모델·프롬프트·코퍼스에서 off/on 각 1회 실행하고 새 질문별 정답셋·감사 행으로 안전·품질·지연 게이트를 검산한다.
