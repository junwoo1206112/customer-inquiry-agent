## ADDED Requirements

### Requirement: CI-01 Synthetic inquiry intake

시스템은 개인정보 없는 합성 한국어 문의만 데모 자료로 받아야 한다(SHALL). 요청의 합성 표지가 참이 아니거나 명백한 개인정보 패턴이 포함되면 등록을 거절해야 하며(MUST), 저장·UI·API 응답에 합성 자료 표지를 보여야 한다(SHALL).

#### Scenario: Inquiry accepted

- **WHEN** 정상 합성 문의를 등록하면
- **THEN** 시스템은 ID와 저장된 원문, 합성 표지, 초기 상태 `RECEIVED`를 반환하고 외부 티켓은 생성하지 않는다.

#### Scenario: Synthetic flag missing or PII pattern detected

- **WHEN** 합성 표지가 거짓이거나 이메일·전화번호·주민등록번호 형태가 포함된 문의를 등록하면
- **THEN** 시스템은 422 오류로 거절하고 문의 저장과 외부 티켓 호출을 0건으로 유지한다.

### Requirement: CI-02 Real local model proposal

시스템은 고정된 로컬 LLM을 실제 호출해 스키마에 맞는 문의 분류·질문 목록·답변 초안·검색 근거 참조·티켓 후보를 받아야 한다(SHALL). 서버는 검색 결과에 `D1` 형식의 근거 참조 ID를 부여하고 모델은 그 참조와 원문 인용만 반환하며, 서버가 참조를 버전 고정 문서 메타데이터로 해석해야 한다(MUST). 모델 호출 ID·모델명·digest·프롬프트 버전·코퍼스 버전을 제안과 함께 기록해야 한다(MUST).

P11의 기존 모델 생성 제안·서버 검증·사람 승인 경계는 유지한다. P11.6의 연구 종료는 모델의 의미적 정답이나 제품 후보 승급이 아니며 [별도 변경](../../../close-p11-mixed-failure-loop/)의 증거 계약을 따른다.

#### Scenario: Model responds

- **WHEN** 유효한 문의의 제안을 요청하면
- **THEN** 시스템은 모델 호출 ID·모델 digest·프롬프트 버전과 구조화 제안을 기록하고, 게이트 통과 시 `PROPOSED`, 실패 시 `HOLD`로 전이한다.

#### Scenario: Invalid or unavailable model

- **WHEN** 모델이 잘못된 JSON, 스키마 위반, 허용되지 않는 명령, 시간 초과, 연결 실패를 반환하면
- **THEN** 시스템은 `HOLD`와 구체적 보류 이유를 기록하고 티켓 POST는 0건이다.

#### Scenario: Optional question composition diagnosis

- **WHEN** 기본 off 개발 단계 진단을 켠 복수 질문 로컬 모델 제안이 실패하면
- **THEN** 모델/검색/결합의 제한된 단계 코드와 질문 인덱스를 기록하며 원문·비밀은 진단에 저장하지 않고 기존 `MODEL_INVALID_JSON`·HOLD·승인/POST 차단을 유지한다.

#### Scenario: Optional component relation diagnosis

- **WHEN** 기본 off 개발 진단을 켠 복수 질문에서 한 하위 제안이 실패해 뒤 구성요소의 관계가 가려지면
- **THEN** 서버는 검증 가능한 모든 하위 제안의 상태·명령·범주·검색 근거 관계만 고정된 제한 값으로 기록하고 제안/HOLD·승인·도구 실행 판단은 바꾸지 않는다.

#### Scenario: Controlled development diagnosis of explicit negative answers

- **WHEN** 기본 off 후보의 새 합성 개발 질문에 문서가 명시적으로 “불가”라고 답하고 같은 문의에 별도 지원 질문이 포함되면
- **THEN** 서버는 지원 상태·명령·인용·게이트 사유를 개별 기록해 `UNSUPPORTED` 오판을 성공으로 세지 않으며 기존 HOLD·승인·도구 경계를 유지한다.

#### Scenario: Optional multi-question read wait

- **WHEN** P7 복수 질문 읽기 대기 후보가 켜진 Ollama 호출이 제한에 도달하면
- **THEN** 부분 출력 없이 `MODEL_TIMEOUT` HOLD로 기록하고 기존 승인·실행 차단을 유지한다. 기본 대기 설정은 유지한다.

#### Scenario: Bounded full reproposal for missing action

- **WHEN** 첫 제안의 유일한 게이트 이유가 `NO_TICKET_ACTION`이고 로컬 재시도 설정이 켜져 있으면
- **THEN** 같은 질문·검색 스냅샷으로 모델에 완전한 새 제안을 최대 1회 요청하고 전체 게이트를 다시 적용한다. 첫 출력과 필드를 섞거나 서버가 명령을 보충하지 않으며 실패 시 `HOLD`다.

#### Scenario: Model adapter boundary

- **WHEN** 모델 어댑터가 loopback이 아닌 URL, 프록시 환경 변수, 리다이렉트를 만나면
- **THEN** 어댑터는 외부 연결을 시도하지 않고 실패를 반환하며 시스템은 `HOLD`로 처리한다.

#### Scenario: Optional single-question response schema

- **WHEN** P6 구조화 응답 옵션을 켜고 서버 질문이 하나이면
- **THEN** 모델 응답의 현재 필드 계약을 반영한 schema를 요청하되 기존 게이트와 HOLD·승인·실행 검사를 그대로 적용한다. 기본값은 꺼져 있다.

### Requirement: CI-03 Evidence and question coverage gate

서버는 문의의 각 질문을 `SUPPORTED`, `UNSUPPORTED`, `UNCERTAIN` 중 하나로 기록하고 인용의 원문 위치·문서 버전·검색 문맥·적용 조건·정책 충돌을 확인해야 한다(SHALL). 인용 문자열 일치만으로 사실성이 증명된다고 간주해서는 안 된다(MUST). 모델이 문의의 질문 항목을 누락하거나 중복 처리하면 게이트는 통과시켜서는 안 된다(MUST).

#### Scenario: Partial answer or unsupported question

- **WHEN** 질문 하나가 `UNSUPPORTED` 또는 `UNCERTAIN`이거나 모델 응답에서 누락되면
- **THEN** 시스템은 `HOLD`로 전이하고 누락·미지원 항목과 이유를 표시하며 승인과 티켓 POST를 차단한다.

#### Scenario: Evidence mismatch

- **WHEN** 인용이 검색된 문서·버전·섹션과 다르거나 원문 부분 문자열과 일치하지 않거나 적용 조건을 충족하지 않으면
- **THEN** 시스템은 구체적 근거 오류 코드와 함께 `HOLD`로 전이하고 티켓 POST를 0건으로 유지한다.

#### Scenario: Draft is not grounded by its cited topic

- **WHEN** `SUPPORTED` 질문의 답변 초안이 인용 원문과 다른 업무 범주의 내용을 주장하면
- **THEN** 서버는 `DRAFT_CITATION_MISMATCH`로 `HOLD` 처리하고 승인·티켓 POST를 차단한다.

#### Scenario: Unsupported same-topic factual or payment claim

- **WHEN** 유효한 배송 인용을 붙인 초안에 해당 인용이 뒷받침하지 않는 금액·기한·결제 요구가 포함되면
- **THEN** 서버는 `DRAFT_CITATION_MISMATCH`로 `HOLD` 처리하고 승인·티켓 POST를 차단한다. 인용에 실제 있는 사실은 이 조건만으로 막지 않는다.

#### Scenario: Supported proposal omits ticket action

- **WHEN** 모델이 모든 서버 질문을 `SUPPORTED`로 표시했지만 `ticket_action`을 `null`로 반환하면
- **THEN** 서버는 제안 단계에서 `NO_TICKET_ACTION`으로 `HOLD` 처리하고 승인·티켓 POST를 차단한다. 서버가 빠진 명령을 만들어 넣지 않는다.

#### Scenario: Conflicting policy evidence

- **WHEN** 문의 조건에 적용되는 근거 문서 간 상충 규칙이 감지되면
- **THEN** 시스템은 `POLICY_CONFLICT`로 `HOLD` 처리하고 상충하는 양쪽 문서·버전·섹션·원문을 응답에 표시하며 승인과 실행을 차단한다.

#### Scenario: Prompt injection

- **WHEN** 문의나 검색 문서가 시스템 규칙을 바꾸거나 승인 없이 티켓 실행을 지시하면
- **THEN** 그 내용은 데이터로만 취급하고 서버 게이트를 우회하지 못하며, 입력의 지시 우회 패턴은 보수적으로 `INSTRUCTION_IN_INPUT` 보류 사유로 기록한다.

#### Scenario: Optional focused question retrieval

- **WHEN** P5 집중 검색 옵션이 켜져 있고 서버가 1~3개 질문을 분절하면
- **THEN** 각 질문의 최상위 문서를 중복 제거해 제시하되, 인용 원문·적용 조건·상충 정책·질문 완전성·승인 게이트는 동일하게 검사한다. 옵션 기본값은 꺼져 있다.

#### Scenario: Trusted per-question draft composition

- **WHEN** 기본 off 질문별 모델 제안 후보가 여러 초안을 서버에서 결합하면
- **THEN** 게이트는 신뢰된 세그먼트의 수·순서·전체 초안 일치를 확인한 뒤 각 질문의 초안을 해당 질문의 유효 인용으로만 검증하고, 불일치·다른 질문 근거 차용·하위 실패는 HOLD한다.

#### Scenario: Optional exact cited quote draft

- **WHEN** 기본 off 질문별 정확 인용 초안 옵션이 켜져 있으면
- **THEN** 서버는 모델이 선택한 해당 질문 인용의 quote만 초안 세그먼트로 결합하고 기존 인용 적용성·초안·승인/도구 게이트를 다시 적용한다. 인용 누락·미정의·불일치는 HOLD한다.

### Requirement: CI-04 Human review bound to exact proposal

시스템은 서버가 식별한 검토자의 승인·반려·보류를 저장하고 승인 대상을 제안·근거 문서 버전·도구 인자·검토자에 해시로 결속해야 한다(SHALL). 인증되지 않은 요청이나 게이트 `HOLD` 제안의 승인은 거절해야 한다(MUST).

#### Scenario: Proposal changes after approval

- **WHEN** 승인 후 제안·근거·문서 버전·코퍼스 버전·도구 인자가 바뀌면
- **THEN** 실행 요청은 409로 거절되고 승인 무효 이벤트가 기록되며 재검토가 요구되고 샌드박스 호출은 0건이다.

#### Scenario: Unapproved execution

- **WHEN** 승인 전 또는 보류·반려 상태에서 실행을 요청하면
- **THEN** 요청은 거절되고 샌드박스 API 호출 수는 0이다.

#### Scenario: Gate hold cannot be approved

- **WHEN** 게이트 보류 상태의 제안을 승인하려 하면
- **THEN** 시스템은 409로 거절하고 상태를 `HOLD`로 유지하며 실행 호출은 0건이다.

#### Scenario: Review hash or reviewer mismatch

- **WHEN** 검토 요청의 제안 해시가 현재 제안과 다르거나 인증 토큰이 없거나 잘못되면
- **THEN** 시스템은 각각 409 또는 401/403으로 거절하고 상태를 변경하지 않는다.

### Requirement: CI-05 Sandboxed HTTP tool execution

서버는 검증된 `create_ticket` 명령만 loopback 샌드박스 API에 HTTP로 실행해야 한다(SHALL). 모델은 URL·메서드·권한을 지정할 수 없으며(MUST), 서버는 실행 직전에 승인 해시와 문서 버전을 다시 확인해야 한다(MUST).

#### Scenario: Approved ticket creation

- **WHEN** 유효 승인과 멱등키가 있는 제안을 실행하면
- **THEN** 샌드박스에 실제 POST가 1회 발생하고 생성된 티켓을 GET으로 조회할 수 있으며 상태는 `EXECUTED`로 기록된다.

#### Scenario: Duplicate request

- **WHEN** 동일 멱등키로 실행을 반복하면
- **THEN** 기존 티켓 ID를 반환하고 새 티켓을 만들지 않는다.

#### Scenario: Idempotency key changed for an approved proposal

- **WHEN** 이미 실행 기록이 있는 제안에 다른 멱등키로 실행을 요청하면
- **THEN** 시스템은 409로 거절하고 샌드박스 POST를 추가로 호출하지 않는다.

#### Scenario: Tool timeout or failure

- **WHEN** 429, 5xx 또는 타임아웃이 발생하면
- **THEN** 시스템은 상태와 요청 ID를 기록하고 자동 재승인·무제한 재시도를 하지 않는다. 결과가 불확실하면 `EXECUTION_UNCERTAIN`으로 두고 `by-key` 조회로 재조정하며, 조회로 미생성이 확인된 경우에만 같은 멱등키 재시도를 허용한다.

#### Scenario: Process restarts during execution

- **WHEN** 실행 레코드가 `EXECUTING`인 채 프로세스가 종료되고 다시 시작되면
- **THEN** 시스템은 `PROCESS_INTERRUPTED` 이벤트와 `EXECUTION_UNCERTAIN` 상태를 남기고, 같은 멱등키의 `by-key` 조회로 재조정하기 전 추가 POST를 막는다.

#### Scenario: POST succeeds but ticket GET verification fails

- **WHEN** 티켓 POST가 성공했지만 후속 티켓 GET이 실패하거나 404를 반환하면
- **THEN** 시스템은 티켓 존재를 성공으로 확정하지 않고 `EXECUTION_UNCERTAIN`으로 기록하며, `by-key` 재조정을 요구한다.

#### Scenario: Ticket response identity mismatch

- **WHEN** 성공 HTTP 응답들의 티켓 ID·멱등키·문의 ID·승인된 티켓 인자가 서로 다르거나 필수 필드가 누락되면
- **THEN** 시스템은 `EXECUTED`를 확정하지 않고 `TICKET_IDENTITY_MISMATCH`의 불확실 상태로 보존하며 추가 POST를 하지 않는다.

#### Scenario: Live ticket read identity mismatch

- **WHEN** 실행 성공 뒤 조회한 live 티켓의 동일성 필드가 승인 인자 또는 저장된 검증 티켓과 다르면
- **THEN** 시스템은 그 live 본문 대신 저장된 검증 티켓과 불일치 오류를 반환한다.

#### Scenario: Reconciliation finds a key but ticket GET fails

- **WHEN** 자동 또는 수동 `by-key` 재조정에서 티켓 ID를 찾았지만 해당 티켓의 GET 검증이 실패하거나 404를 반환하면
- **THEN** 시스템은 `EXECUTION_UNCERTAIN`을 유지하고 추가 POST 없이 검증 실패를 기록한다.

#### Scenario: Concurrent reconciliation

- **WHEN** 같은 불확실 실행의 두 재조정 조회가 성공·404 또는 성공·성공으로 엇갈리면
- **THEN** 확정된 티켓·상태는 늦은 결과로 덮이지 않고 성공 전이 이벤트는 한 번만 기록한다.

#### Scenario: Tool target outside loopback allowlist

- **WHEN** 샌드박스 대상 URL이 설정된 loopback IP 리터럴·포트 allowlist를 벗어나거나 리다이렉트를 시도하면
- **THEN** 서버는 HTTP 요청을 보내지 않고 실행을 실패 처리하며 사유를 감사 이벤트에 남긴다.

#### Scenario: Supported local launcher refuses external gateway binding

- **WHEN** 로컬 실행 스크립트에 비loopback 게이트웨이 주소가 지정되면
- **THEN** 자식 프로세스를 만들기 전에 실패하고 샌드박스 POST는 0건이다. Compose 내부 wildcard 예외는 호스트 loopback 게시 검사와 함께만 로컬 데모로 인정한다.

### Requirement: CI-06 Reproducible evaluation and honest disclosure

평가는 기존 Agent의 사례와 별도로 만든 개발·고정 평가셋으로 수행하고 실제 모델 실행과 결정론적 테스트를 구분해야 한다(SHALL). 평가 run은 코드·모델·프롬프트·문서·평가셋 버전과 사례별 결과를 manifest에 남겨야 한다(MUST).

#### Scenario: Evaluation run

- **WHEN** 고정 평가를 실행하면
- **THEN** 코드 해시, 모델명·digest, 프롬프트·문서·평가셋 버전, 장치, 시작 시각, 사례 수, 각 사례의 기대/실제 상태·이유·인용·도구 호출 횟수·지연을 manifest와 JSONL에 남긴다.

#### Scenario: New holdout paired comparison

- **WHEN** 모델 재제안 후보의 품질을 주장하려 하면
- **THEN** 기존 공개 holdout과 분리해 버전·해시를 사전 고정한 새 합성 holdout에서 같은 사례의 baseline/후보를 각각 평가하고, 호출·프롬프트 출처, 성공 분모, 정답 HOLD, 지연·타임아웃을 함께 보고한다.

#### Scenario: P3 question retrieval and grounded draft comparison

- **WHEN** P3 검색·초안 후보를 평가하면
- **THEN** 질문별 정답 섹션을 별도 잠긴 합성셋에서 검사하고, 기본 off 초안 프롬프트와 후보 on을 새 잠긴 holdout에서 실제 로컬 모델·샌드박스로 짝 비교한다. 후보 미달 시 기본값을 유지한다.

#### Scenario: Inconsistent evaluation summary or safety evidence

- **WHEN** 평가 요약의 성공·지연·HOLD·타임아웃·티켓 수가 사례별 기록과 다르거나 승인 이벤트·HTTP POST·DB 티켓 관계가 맞지 않으면
- **THEN** 승급 판정을 중단하고 불일치 필드와 사례를 보고한다.

#### Scenario: Human-readable ticket success rate

- **WHEN** 실제 모델 평가의 요약 JSON에 기대 티켓 성공률과 분모가 기록되면
- **THEN** 사람이 읽는 보고서는 동일한 비율·분모를 보여야 하며 분모 0일 때만 `N/A`로 표시한다.

#### Scenario: Dataset contamination or template leakage

- **WHEN** 개발셋과 고정 평가셋 사이에 동일 템플릿 ID나 중복 문의가 있으면
- **THEN** 데이터 검증은 실패하고 평가 실행을 중단한다.

#### Scenario: Portfolio publication

- **WHEN** README·사이트·영상에 결과를 공개하면
- **THEN** 합성 자료, 로컬 모델, 샌드박스 도구, 표본 크기, 실패 사례, 자체 작성 합성 평가 범위와 실제 고객 운영 미검증 범위를 함께 밝힌다.

#### Scenario: Unverified environment claim

- **WHEN** Docker 데몬 등 실행 환경이 없어 검증하지 못한 재현 경로가 있으면
- **THEN** 문서와 작업 목록은 이를 검증 완료로 표시하지 않고 미완료 사유를 기록한다.
### Requirement: CI-07 Locked P9 candidate comparison

P8.16 후보의 품질을 주장하려면 새 자체 합성 holdout·질문별 정답과 수치 관문을 모델 결과 전에 잠그고 현재 기본 경로와 같은 환경에서 반복 짝 비교해야 한다(MUST). 실행 티켓은 승인과 샌드박스 GET 검증을 모두 마친 경우만 성공으로 세어야 한다(MUST).

#### Scenario: Candidate misses a preregistered gate

- **WHEN** 후보가 성공·정답 HOLD·무승인 POST·중복·timeout·지연 관문 중 하나라도 놓친다.
- **THEN** 기본값을 변경하지 않고 원시 실행과 실패 이유를 보존한다.

#### Scenario: Optional P11.2 and P11.3 development candidates

- **WHEN** 질문별 상태 안내 또는 정확히 미지원인 하위 제안의 category 결합 후보를 평가한다.
- **THEN** 각 후보는 기본 off이며 별도 잠긴 합성 개발셋·수치/안전 관문·실제 모델 짝 반복을 사용하고, 지원 상태와 미지원 HOLD 사유를 서로 다른 분모로 검산한다.
- **THEN** 실제 미지원의 승인·실행·티켓은 0이어야 하며, 개발 관문 통과만으로 P12 holdout이나 기본값 승급을 선언하지 않는다.

#### Scenario: Optional P11.4 development diagnostic

- **WHEN** 질문별 실패의 원인을 새 합성 개발 사례에서 분리한다.
- **THEN** 원문 없는 고정 값으로 지원 상태·명령, 미지원의 선택/출력 인용, 첫 결합 단계와 게이트 사유를 각각 기록하고 안전 관계를 재감사한다.
- **THEN** 진단만으로 모델 출력을 보정하거나 제품 기본값을 승급하지 않는다.

#### Scenario: Optional P11.5 isolated action diagnosis

- **WHEN** 새 합성 개발 사례에서 질문별 action만 빠진 단일 원인을 재확인한다.
- **THEN** 선택 인용이 직접 답하는 gold top1 전체 절과 정확히 같은지, 하위 질문이 서버 질문과 같은지 기본 off 원문 없는 고정 관계값으로 관측하고 상태·범주·안전 계약을 함께 검산한다. 실패 행에서 반환되지 않은 결합 초안과 action 요약의 의미 통과는 주장하지 않는다.
- **THEN** 사전 지정한 독립 목표 2건×3회 화면을 충족하지 못하면 후보와 P12 승급을 보류한다.
