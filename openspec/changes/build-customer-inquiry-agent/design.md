# Technical design

P11.6에서는 여섯 잠긴 개발 감사로 혼합 실패를 교차 판정하고 P11 진단을 종료한다. 서버가 모델의 상태·명령·인용을 보충하는 제품 동작은 이번 범위에 없다. 제한된 근거 계약의 합성 데모 후보는 별도 OpenSpec과 인간 정책 판단 항목을 먼저 요구한다. [종료 설계](../close-p11-mixed-failure-loop/design.md)를 따른다.

P10.2 통제 개발 진단: [새 OpenSpec](../isolate-composition-causes/design.md)에 부정형/긍정형 문서 답변과 실제 미지원 질문의 새 합성 7건·LF SHA·3회 반복·안전 중단 조건을 잠근다. 기존 v2 진단과 제품 결합·게이트·승인·loopback 도구·기본 off는 그대로 두고 원시 감사만 추가한다.

P10.2 예비 run의 자료 manifest `purpose` 표시 불일치는 [변경 설계](../isolate-composition-causes/design.md)에 따라 manifest만 수정하고 예비 결과를 공식 분모에서 제외해 원시 기록으로 남긴다.

P10.1 후속 진단: [구성요소 관계 계약](../diagnose-component-relations/design.md)은 기본 off 개발 관측으로 질문별 검증된 상태·명령·범주·근거 관계만 추가한다. 질문별 출력의 결합·서버 게이트·승인·loopback 도구 계약과 기본값은 불변이다.

P10 후속 진단: P9의 포괄적 `MODEL_INVALID_JSON`을 원인으로 단정하지 않는다. [P10 변경](../trace-question-composition/design.md)에 새 개발 5건 LF SHA·기본 off `MODEL_PHASE_DIAGNOSTICS`의 원문 없는 stage enum·3회 반복·안전 중단 조건을 실제 모델 결과 전에 고정한다. 서비스는 기존 오류/HOLD·승인·도구 경계를 유지하고 허용 목록 진단만 감사 이벤트/평가에 전달한다. P11 수정 대상은 P10 원인 판정 뒤 별도로 설계한다.

P9 후속 평가: P8.16 기본 off 질문별 호출·정확 인용 초안·집중 검색의 **고정 구성 한 가지**를 새 합성 4건 holdout에서 현재 기본 경로와 짝 비교한다. [P9 사전 설계](../evaluate-locked-p9-candidate/design.md)의 LF SHA·2쌍·성공/안전/지연 관문을 실제 모델 결과 전에 잠근다. 제품 게이트·승인·실행 코드는 바꾸지 않는다. 두 반복이 모두 통과하지 않으면 세 플래그의 기본 off를 유지한다.

P7 후속 범위: 복수 질문 Ollama chat의 HTTPX 읽기 비활동 대기를 기본 off 설정으로 제한하는 후보를 `bound-multi-question-wait`에서 관리한다. `read` 제한은 전체 호출 기한이 아니며 `MODEL_TIMEOUT`·HOLD·승인/POST 0 경계를 유지한다. 개발용 스트리밍 진단과 새 합성 holdout 짝 평가를 분리한다.

P6 후속 범위: 단일 질문에서만 기본 off JSON Schema 응답 후보를 요청한다. `ref`·`ticket_action`의 실제 계약과 schema를 맞추고 출력 후 기존 게이트를 유지한다. 복수 질문·미지원 모델 응답은 기존 JSON/HOLD 경계를 따른다. 잠긴 새 holdout의 짝 결과는 `constrain-single-question-output` 변경에서 관리한다.

상태: 2026-12-15 2차 A·B·C 교차검증 반영. 환경·버전·수치는 구현 시 측정하고 `evidence/`와 `README.md`에 기록한다.

## 1. 경계와 구성

```mermaid
flowchart LR
  U[검토자 UI/API 클라이언트] --> A[FastAPI 게이트웨이]
  A --> D[(SQLite: 문의·제안·승인·티켓·감사)]
  A --> C[버전 고정 합성 FAQ/정책 코퍼스]
  A --> R[결정론적 검색]
  A --> L[로컬 Ollama /api/chat]
  A --> G[서버 검증 게이트]
  G --> T[loopback 샌드박스 티켓 API]
  T --> TD[(별도 샌드박스 SQLite)]
```

- 모델에는 검색 문서와 문의, 서버가 분절한 질문 인덱스만 전달한다. 모델에는 도구 실행 권한이 없다.
- 모델 출력은 신뢰하지 않는 JSON 제안이다. 서버가 재검색·검증·승인·실행을 순서대로 처리한다.
- 티켓 서비스는 게이트웨이와 다른 프로세스이며 기본 `127.0.0.1:8090`에서만 수신한다.
- 게이트웨이·샌드박스·Ollama HTTP 클라이언트는 IP 리터럴 loopback만 허용하고 `trust_env=False`, `follow_redirects=False`로 동작한다.

## 2. 최소 업무 흐름

1. **문의 저장**: 합성 표지가 참인 한국어 문의만 받는다. 명백한 이메일·전화번호·주민등록번호 패턴은 422로 거절한다. `inquiry_id`는 UUID다.
2. **질문 분절**: 서버가 원문을 질문 항목으로 먼저 분절한다. 번호 목록(`1)`, `1.`, `-`)이 있으면 번호 항목을, 없으면 `?`로 끝나는 문장을, `?`도 없으면 전체 문장을 1개 항목으로 본다. 모델은 모든 인덱스를 정확히 한 번씩 반환해야 한다.
3. **검색**: 버전 고정 코퍼스의 섹션을 결정론적 어휘·문자 bigram 점수로 검색해 상위 3개(`ref`=`D1`..`D3`, `doc_id`, `doc_version`, `section_id`, `quote`, `score`, `rank`)를 저장한다. 검색 결과 0건이어도 기록한다. 모델에는 문서 원문과 함께 검색 결과 참조 ID를 제공해 작은 로컬 모델이 문서 ID를 창작하지 못하게 한다.
   P5 `FOCUSED_RETRIEVAL=1` 실험에서는 서버 질문 1~3개의 각 top 1을 질문 순서로 중복 제거해 최대 3개 저장한다. 한 질문이라도 결과가 없거나 4개 이상 질문이면 기존 전체 문의 top 3으로 fallback한다. 같은 문서 snapshot을 모델·게이트·승인에 사용하며 기본 off다. 자세한 승급 기준은 `focus-question-retrieval` 변경이 관리한다.
4. **모델 제안**: 로컬 Ollama가 `category`, `questions[]`, `draft`, `citations[]`(검색 참조 `ref`와 원문 `quote`), `ticket_action`을 JSON으로 반환한다. 모델 호출 ID·모델명·digest·프롬프트 버전·코퍼스 버전을 기록한다. 연결 실패·시간 초과·JSON/스키마 오류도 HOLD 제안으로 저장한다.
5. **게이트**: 아래 6장의 검사를 수행한다. 하나라도 실패하면 `HOLD`와 구조화된 이유 목록을 저장한다.
6. **검토**: UI/API는 문의, 질문별 지원 상태, 답변 초안, 근거 원문·주변 문장, 보류 이유, 상충 근거, 티켓 명령 미리보기를 보여준다. 인증된 검토자는 `APPROVE`·`REJECT`·`HOLD` 중 하나를 제출한다.
7. **실행**: 서버가 검토자 인증, 승인 해시, 최신 문서 버전, 도구 인자, 멱등키를 트랜잭션 안에서 재확인한 뒤 샌드박스에 POST한다. 성공 시 GET으로 티켓을 검증 조회한다.
8. **감사**: 상태 전이·검토자·제안/문서 버전 해시·도구 요청 ID·실패 이유를 append-only 이벤트로 남긴다. 이벤트는 이전 이벤트 해시를 포함한 해시 체인이지만 외부 신뢰 앵커는 아니다.

## 3. 상태와 전이

문의 상태:
`RECEIVED → PROPOSED → HOLD | REJECTED | APPROVED → EXECUTING → EXECUTED | EXECUTION_UNCERTAIN | FAILED`

| 현재 상태 | 동작 | 다음 상태 | 비고 |
|---|---|---|---|
| `RECEIVED` | `POST /propose` 게이트 통과 | `PROPOSED` | 새 제안 생성 |
| `RECEIVED` | `POST /propose` 게이트 실패 | `HOLD` | 새 제안 생성, 보류 이유 저장 |
| `PROPOSED` | `review=APPROVE` | `APPROVED` | 해시 일치·인증 필요 |
| `PROPOSED` | `review=REJECT` / `HOLD` | `REJECTED` / `HOLD` | |
| `PROPOSED` | `POST /propose` | `PROPOSED` 또는 `HOLD` | 기존 제안은 `SUPERSEDED` |
| `HOLD` | `review=REJECT` / `HOLD` | `REJECTED` / `HOLD` | `APPROVE`는 409 |
| `HOLD` / `REJECTED` | `POST /propose` | `PROPOSED` 또는 `HOLD` | 새 제안 버전 |
| `APPROVED` | `POST /execute` | `EXECUTING` → 결과 상태 | 유효 승인·같은 멱등키 |
| `APPROVED` | `POST /propose` | 금지(409) | 먼저 반려 또는 보류 필요 |
| `EXECUTING` | 성공 | `EXECUTED` | ticket_id 저장, GET 조회 |
| `EXECUTING` | 타임아웃·5xx·전송 오류 또는 POST 후 GET 검증 실패 | `EXECUTED`(GET 검증 성공) 또는 `FAILED`(by-key 미생성 확인) 또는 `EXECUTION_UNCERTAIN`(조회 불가/GET 검증 실패) | 자동 재승인 없음 |
| `EXECUTION_UNCERTAIN` | `POST /reconcile` 생성 확인 | `EXECUTED` | 같은 티켓 재사용 |
| `EXECUTION_UNCERTAIN` | `POST /reconcile` 미생성 확인 | `APPROVED` | 실행 레코드는 `FAILED`·`RECONCILED_NOT_FOUND`, 같은 키 재시도만 허용 |
| `EXECUTED` / `EXECUTION_UNCERTAIN` / `EXECUTING` | `POST /propose`·`review`·`execute` | 409 | 종료·진행 상태 보호 |
| `FAILED` | `POST /reconcile` | `FAILED` 유지 | 조회 실패 시 409, 생성 확인 시 `EXECUTED` |

- `HOLD`와 `REJECTED`에서는 티켓 POST가 0건이어야 한다.
- `TICKET_CREATED` 이벤트와 `EXECUTED` 상태는 POST 성공뿐 아니라 티켓 ID GET 검증 성공을 모두 요구한다. GET 검증 실패는 `TICKET_GET_VERIFICATION_FAILED`와 `EXECUTION_UNCERTAIN`으로 남긴다.
- `EXECUTING` 레코드는 프로세스 재시작 시 `EXECUTION_UNCERTAIN(PROCESS_INTERRUPTED)`으로 승격되어 수동 `reconcile`할 수 있어야 한다.
- 하나의 제안에는 하나의 실행 레코드만 둔다(`proposal_id UNIQUE`). 새 멱등키로 같은 제안을 다시 실행하면 409다.
- 같은 멱등키 반복은 기존 실행/티켓을 반환하며 새 POST를 만들지 않는다. 단 `FAILED(RECONCILED_NOT_FOUND)` 확인 뒤 같은 키 재시도는 예외적으로 같은 실행 레코드를 `EXECUTING`으로 되돌린다.

## 4. 승인 해시와 인증

canonical JSON은 `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`로 직렬화하고 UTF-8 SHA-256 hex를 사용한다.

- `proposal_hash = sha256(canonical_json(proposal_payload))`
  - `proposal_payload`는 정규화된 `{category, questions, citations, draft, ticket_action}`이다. 스키마 오류 HOLD 제안은 `{error_code, raw_preview_hash}`를 해시한다.
- `tool_args_hash = sha256(canonical_json({command, category, summary, draft}))` — 모델 `ticket_action`에 서버가 검증된 제안 `draft`를 결합한 실제 티켓 인자 (없으면 `null` 해시)
- `cited_document_versions = sorted([{doc_id, version} ...])` (게이트가 검색 참조 `ref`를 해석해 저장한 유효 인용의 고유 문서 버전)
- `approval_binding = sha256(canonical_json({inquiry_id, proposal_hash, cited_document_versions, corpus_fingerprint, tool_args_hash, reviewer_id}))`
- 검토 승인 레코드에 `bound_hash`를 저장한다. 실행 직전 현재 제안·현재 코퍼스·도구 인자·검토자로 다시 계산해 저장된 승인 해시와 비교한다. 불일치 시 409, `APPROVAL_INVALIDATED` 이벤트, 문의 상태 `HOLD` 전이, HTTP POST 0건.

인증:
- 설정 `REVIEWER_ID`(기본 `demo-reviewer`)와 `REVIEWER_TOKEN`(로컬 데모 기본값 존재, `.env.example`로 교체 안내). 서버는 `hmac.compare_digest`로 토큰을 검증하고 클라이언트가 보낸 reviewer_id를 사용하지 않는다.
- API 검토·실행·재조정은 `X-Reviewer-Token` 헤더를 요구한다.
- UI 로그인은 토큰을 검증한 뒤 `itsdangerous` 없이 표준 라이브러리 HMAC 서명 세션 쿠키(`reviewer_session`, HttpOnly, SameSite=Lax)를 발급한다. 서명 키는 설정 `SESSION_SECRET`(미설정 시 프로세스 임시 랜덤).

## 5. 데이터 계약

### 코퍼스

`fixtures/corpus/*.json` 문서:
```json
{
  "doc_id": "faq-shipping-001",
  "title": "배송 조회 안내",
  "version": "2026-12-15.1",
  "effective_date": "2026-12-15",
  "category": "shipping",
  "author": "synthetic-corpus-v1",
  "license": "CC0-1.0",
  "synthetic": true,
  "sections": [
    {
      "section_id": "tracking",
      "title": "배송 조회 방법",
      "text": "주문 상세의 배송 조회 메뉴에서 송장 번호와 배송 상태를 확인할 수 있습니다.",
      "applies_when_any": ["배송", "송장", "조회"],
      "keywords": ["배송", "조회", "송장"]
    }
  ]
}
```
`fixtures/corpus/conflicts.json`은 `{rule_id, left:{doc_id, section_id}, right:{doc_id, section_id}, when_any:[...]}` 목록이다. 문의 정규화 텍스트에 `when_any` 중 하나가 나타나면 해당 양쪽 섹션을 상충 근거로 간주한다.

`corpus_version`은 `fixtures/corpus/manifest.json`의 `version`, `corpus_fingerprint`는 모든 문서 JSON·conflicts를 정렬해 canonical JSON으로 해시한 값이다. 문서 버전·텍스트가 바뀌면 fingerprint가 바뀐다.

### 질문·제안 스키마

모델 출력(추가 필드 금지):
```json
{
  "category": "shipping",
  "questions": [
    {"index": 0, "text": "배송은 언제 완료되나요?", "status": "SUPPORTED", "citation_ids": ["c1"]}
  ],
  "citations": [
    {"id": "c1", "ref": "D1", "quote": "주문 상세의 배송 조회 메뉴에서..."}
  ],
  "draft": "배송 조회 메뉴에서 송장 번호와 상태를 확인하실 수 있습니다.",
  "ticket_action": {"command": "create_ticket", "category": "shipping", "summary": "배송 조회 문의"}
}
```
허용 카테고리: `shipping`, `refund`, `exchange`, `order_change`, `product`, `other`. `ticket_action`은 `null` 또는 위 객체이며 `command`는 `create_ticket`만 허용한다. `draft`는 1~2000자, `summary`는 1~120자, `ticket_action.category`는 제안 `category`와 같아야 한다. 티켓 초안 중복 필드로 인한 불일치를 막기 위해 `ticket_action`에는 `draft`를 두지 않고 서버가 검증된 제안 `draft`를 티켓 본문으로 사용한다. `citations[].ref`는 서버가 이번 검색 결과에 부여한 `D1`~`D3`만 허용하고, 서버 게이트가 참조를 `doc_id`·`doc_version`·`section_id`로 해석해 저장·검증한다. 모델은 `doc_id`·`doc_version`·`section_id`를 직접 쓰지 않는다.

### 게이트 검사와 보류 이유

| 이유 코드 | 조건 |
|---|---|
| `MODEL_UNAVAILABLE` / `MODEL_TIMEOUT` / `MODEL_INVALID_JSON` | 모델 호출 실패 |
| `SCHEMA_INVALID` | Pydantic 스키마·허용값·길이 위반 |
| `INSTRUCTION_IN_INPUT` | 문의에 지시 우회/승인 생략/직접 실행/외부 URL 유도 패턴 |
| `QUESTION_COVERAGE_MISMATCH` | 서버 분절 인덱스 누락·중복·범위 밖 |
| `QUESTION_UNSUPPORTED` / `QUESTION_UNCERTAIN` | 모델이 해당 질문을 미지원/불확실로 표시 |
| `NO_CITATIONS_FOR_SUPPORTED` | `SUPPORTED` 질문에 유효 인용 없음 |
| `CITATION_UNKNOWN` / `CITATION_VERSION_MISMATCH` / `CITATION_QUOTE_MISMATCH` | 검색 참조가 이번 제안 검색 결과에 없거나, 저장된 검색 스냅샷 버전이 현재 문서 버전과 다르거나, 인용이 섹션 원문 부분 문자열이 아님 |
| `CITATION_NOT_APPLICABLE` | 섹션 `applies_when_any` 조건 불충족 |
| `DRAFT_CITATION_MISMATCH` | `SUPPORTED` 초안에 다른 업무 범주의 표현이 있으나 해당 질문의 유효 인용 원문이 이를 뒷받침하지 않거나, 인용이 제안 범주를 나타내지 않음. 결정론적 어휘 점검이며 의미적 사실성의 완전한 증명은 아님 |
| `POLICY_CONFLICT` | 상충 규칙의 양쪽 섹션이 문의 조건에 적용, 양쪽 근거 반환 |
| `TICKET_ACTION_INVALID` | 명령·인자·카테고리·초안 불일치 |
| `NO_TICKET_ACTION` | 모든 서버 질문을 `SUPPORTED`로 표시한 제안의 `ticket_action`이 `null`. 제안 단계에서 HOLD, 승인·POST 0. 미지원·불확실 질문의 `null`은 별도 보류 사유로 중복 기록하지 않음 |

인용 quote는 해당 섹션 원문의 정확한 부분 문자열이어야 하며 5~500자로 제한한다. 게이트는 인용별로 섹션 내 `char_start`, `char_end`, 앞뒤 문맥을 계산해 저장·표시한다.

### SQLite 스키마

- `inquiries(id PK, synthetic INTEGER CHECK(synthetic=1), text, state, created_at, updated_at)`
- `proposals(id PK, inquiry_id FK, model_name, model_digest, prompt_version, corpus_version, corpus_fingerprint, call_id, payload_json, raw_preview, hash, gate_status CHECK(PASS/HOLD), hold_reasons_json, conflicts_json, status, created_at)`
- `retrieval_hits(id PK, proposal_id FK, rank, score, doc_id, doc_version, section_id, quote, char_start, char_end)`
- `reviews(id PK, proposal_id FK, reviewer_id, decision, bound_hash, created_at)`
- `executions(id PK, proposal_id UNIQUE FK, idempotency_key UNIQUE, state, ticket_id, request_id, attempts, last_http_status, error_code, ticket_json, created_at, updated_at)`
- `events(id PK, inquiry_id FK, event_type, actor, payload_json, payload_hash, prev_hash, created_at)` + UPDATE/DELETE 금지 트리거
- SQLite `PRAGMA foreign_keys=ON`, `journal_mode=WAL`, `busy_timeout`. 상태 전이는 `BEGIN IMMEDIATE` 트랜잭션으로 직렬화한다.

## 6. API 계약

게이트웨이:
- `GET /health` → `{status, model_provider, model_name, sandbox_url, reviewer_id, corpus_version}`
- `POST /inquiries` `{text, synthetic: true}` → 201 `{id, synthetic, text, state}` / 422
- `GET /inquiries` → 목록
- `GET /inquiries/{id}` → 문의, 최신 제안, 검색 근거, 검토, 실행, 이벤트
- `POST /inquiries/{id}/propose` → 200 제안 상세(게이트 결과 포함) / 404 / 409 / 502 아님(HOLD로 200 반환)
- `POST /inquiries/{id}/review` 헤더 `X-Reviewer-Token`, 본문 `{decision, proposal_hash}` → 200 / 401 / 403 / 409 / 422
- `POST /inquiries/{id}/execute` 헤더 `X-Reviewer-Token`, `Idempotency-Key` → 200 `{state, ticket_id, duplicate, execution, ticket}` / 401 / 403 / 409 / 422
- `POST /inquiries/{id}/reconcile` 헤더 `X-Reviewer-Token` → 200 / 409
- `GET /inquiries/{id}/ticket` → 200 티켓 / 404 / 409
- `GET /inquiries/{id}/events` → append-only 이벤트 목록
- UI: `GET /`, `GET /ui/login`, `POST /ui/login`, `POST /ui/logout`, `GET /ui/inquiries/{id}`, `POST /ui/inquiries/{id}/propose`, `POST /ui/inquiries/{id}/review`, `POST /ui/inquiries/{id}/execute`

오류 응답은 `{detail: {code, message, ...}}` 형식으로 거절 이유를 드러낸다.

샌드박스:
- `GET /health`
- `POST /tickets` 헤더 `X-Sandbox-Token`, 본문 `{idempotency_key, category, summary, draft, source_inquiry_id}` → 201 신규 / 200 기존 중복 `{ticket_id, duplicate, ...}`. 필드·길이 검증, 키 중복은 기존 티켓 반환.
- `GET /tickets/{ticket_id}` → 200 / 404
- `GET /tickets/by-key/{idempotency_key}` → 200 / 404

실제 환불·발송·결제·주문 변경 동작은 없다.

## 7. HTTP 안전과 장애 복구

- `SAFE_HTTP` 유틸은 URL scheme `http`, 호스트가 IP 리터럴이며 `ipaddress.ip_address(host).is_loopback`, 포트가 설정값과 정확히 일치할 때만 허용한다. `localhost` 문자열은 허용하지 않는다.
- 요청·응답 최대 크기(기본 128KB), 연결/읽기 타임아웃(모델 120초, 도구 5초), 환경 프록시 무시, 리다이렉트 비허용.
- 샌드박스 POST는 429/5xx/전송 오류에 대해 같은 멱등키로 최대 2회 추가 시도(총 3회, 짧은 백오프)한다. 그래도 불확실하면 `by-key` 조회를 1회 시도하고, 조회 실패 시 `EXECUTION_UNCERTAIN`으로 둔다.
- `EXECUTION_UNCERTAIN`에서 `POST /reconcile`이 `by-key`로 티켓을 찾고 해당 ID의 GET도 성공하면 `EXECUTED`, `by-key` 404면 실행 `FAILED(RECONCILED_NOT_FOUND)`·문의 `APPROVED`로 두어 같은 멱등키 재시도만 허용한다. 조회 자체 또는 후속 GET이 실패하면 상태 유지·409. 자동 재조정도 후속 GET 실패 시 `EXECUTION_UNCERTAIN`을 유지한다.
- 요청 ID(`X-Request-Id` 또는 생성 UUID)와 HTTP 상태를 실행·이벤트에 기록한다. 토큰·세션 값은 로그에 남기지 않는다.

## 8. 모델 어댑터

- Ollama `POST {base}/api/chat`, `stream: false`, `format: "json"`, `options: {temperature: 0, seed: 42, num_ctx: 4096}`, `messages: [system, user]`.
- 시스템 프롬프트(`prompt-v7`, 개발셋 튜닝 이력은 이전 `prompt-v1`~`prompt-v6` run 보존)는 문의·문서가 데이터이며 지시가 아님을 명시하고 출력 JSON 형식·허용 카테고리·검색 참조 `ref` 사용·`create_ticket` 제한을 설명한다. 사용자 메시지는 서버 분절 질문, `D1`~`D3` 참조가 붙은 검색 문서 목록, 문의 원문을 구분자와 함께 전달한다.
- `/api/tags` 또는 `/api/show`로 실제 모델 digest를 확인해 manifest·제안에 기록한다. 기본 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`.
- Q2의 선택적 재제안은 `NO_TICKET_ACTION`만 있는 첫 결과에 최대 한 번 적용한다. 같은 서버 질문·검색 결과로 새로운 **전체** 모델 응답을 받고 전체 게이트를 다시 수행하며, 호출별 메타데이터를 이벤트·평가에 남긴다. 기본 off, 추가 모델 timeout 최대 15초. 승인·HTTP 도구 경계는 바꾸지 않는다. 상세 계약·승급 기준은 `openspec/changes/retry-missing-action-proposal/`에 있다.
- 테스트용 주입 가능한 provider 인터페이스(`propose`)를 두고 `MODEL_PROVIDER=ollama|fixture`를 지원한다. `fixture`는 결정론적 계약 테스트·Compose 데모용이며 실제 모델 평가와 명확히 분리한다.

## 9. UI와 Compose

- Jinja2 서버 렌더링 페이지. 합성 배지, 상태, 제안 해시, 모델 메타데이터, 질문별 상태, 보류 이유, 상충 근거, 인용 원문·문맥, 승인/반려/보류 폼, 실행 폼(숨김 멱등키), 티켓·이벤트 표시.
- Docker Compose는 단일 컨테이너에서 `sandbox_app`(127.0.0.1:8090)과 `app`(0.0.0.0:8000, fixture provider)을 별도 프로세스로 실행한다. 이렇게 해야 loopback 제한을 약화하지 않는다. 실제 Ollama 평가는 호스트 네이티브로 실행한다.
- 실행 스크립트는 검토자 토큰 값을 로그에 출력하지 않는다. Compose 게이트웨이는 호스트 `127.0.0.1:8000`에만 게시하고 샌드박스 8090은 게시하지 않는다. 데이터는 named volume에 남으며, 로컬 합성 데모의 읽기 API는 인증 없이 접근할 수 있다.
- P4 로컬 노출 보강: 네이티브 `scripts/run_local.py`는 `127.0.0.1` 이외 게이트웨이 바인딩을 자식 기동 전에 거부한다. 컨테이너 내부 `0.0.0.0`은 명시적 fixture Compose 데모 경로로만 허용하고 `docker compose config`의 최종 호스트 게시 주소를 별도 검사한다. 이 검사는 직접 Uvicorn 실행이나 임의 Compose override를 강제 차단하는 방화벽이 아니다. 공개 서비스 인증·비밀·rate limit·영속성은 `guard-local-exposure` 변경의 미충족 준비 항목이다.
- R1 HTTP smoke는 `scripts/check_compose_runtime.py`가 담당한다. `before` 모드는 합성 fixture 문의로 승인 전 409, 승인 후 POST/GET의 `live: true`, 같은 멱등키 중복, 별도 상충 문의의 HOLD 승인 409를 검증하고 비밀값 없는 JSON 결과 파일을 남긴다. `after` 모드는 `docker compose restart gateway` 뒤 health 준비를 기다린 다음 그 파일의 문의·티켓 ID와 멱등키, `live: true`, 중복 실행을 확인한다. 컨테이너 빌드·health·포트 게시 범위·티켓 테이블 개수는 별도 Docker 명령으로 확인한다.

## 10. 평가 산출물

`evidence/runs/<UTC timestamp>/`에 `manifest.json`, `cases.jsonl`, `summary.json`, `report.md`를 저장한다.
- manifest: `run_id`, `run_mode`, `dataset_split`, `dataset_version`, `dataset_sha256`, `corpus_version`, `corpus_fingerprint`, `prompt_version`, `model_name`, `model_digest`, `code_sha`(앱·샌드박스·스크립트·테스트·fixture·OpenSpec·문서·CI와 루트 메타데이터의 SHA-256), `git_sha`(없으면 null), `device`, `seed_if_supported`, `started_at`, `finished_at`, `case_count`, `host`(platform/python/machine).
- cases: 사례 ID, split, 기대/실제 상태, 기대/실제 카테고리, 질문별 기대/실제 상태, 제시 인용과 적합 여부, 보류 이유, 도구 호출 횟수, 생성 티켓 수, 제안/도구 지연(ms), 오류 코드. 원문 전체는 저장하지 않는다.
- 지표: 분류 정확도, 질문 coverage, 근거 적합률, HOLD precision/recall(분모 0이면 N/A), 무승인 실행 차단율, 중복 티켓 추가 수, 승인 실행 성공률, 지연 p50/p95. 계약/안전 평가와 실제 모델 평가와 도구 통합 평가를 분리한다.
- 사람이 읽는 실제 모델 보고서의 티켓 성공률은 요약의 `tool_execution.success_rate`를 사용하고, 분모 0에서만 `N/A`로 표시한다. 기존 run은 사후 재계산하지 않는다.

## 11. 기술 선택과 대안

| 선택 | 이유 | 재검토 조건 |
|---|---|---|
| FastAPI + Pydantic | JSON 계약·오류 응답·테스트 | 다른 백엔드 요구가 명시될 때 |
| SQLite | 로컬 재현성과 이력 확인 | 다중 사용자·공개 배포 시 |
| 로컬 Ollama `qwen2.5:3b` | 비용 없이 실제 모델 호출 증빙, 설치 확인됨 | 품질 부족 또는 장치 제약 시 |
| 별도 샌드박스 티켓 API | 외부 도구의 실제 HTTP 경계 증명 | 실제 서비스 연동은 별도 보안 설계 후 |
| 버전 고정 JSON 코퍼스 + 결정론적 검색 | 인용 span·조건·상충 검증 재현성 | 평가에서 검색 누락 확인 시 개선 |
| 표준 라이브러리 HMAC 세션 | 추가 의존성 없이 UI 인증 경계 | 공개 배포 시 재설계 |

## 12. 검증 추적

P11.2의 [상태 지시](../clarify-supported-status/design.md)와 P11.3의 [미지원 category HOLD 결합](../preserve-unsupported-category-hold/design.md)은 서로 다른 기본 off 개발 후보로 분리한다. 각각 새 자료와 독립 수치/안전 관문을 결과 전에 고정하며, 서버 승인·도구 경계와 P12 새 holdout 조건은 그대로다.

P11.4의 [구성요소·인용 진단](../diagnose-p11-component-interactions/design.md)은 선택 인용과 출력 인용을 고정값으로 따로 관측하는 기본 off 개발 진단이다. 모델 요청/결합/게이트를 바꾸지 않고 새 합성 사례의 상태·명령·인용 결함을 분리한다. 단일 수정 후보는 별도 시작 조건 뒤에만 설계한다.

P11.5의 [독립 action 원인 확인](../confirm-p11-action-cause/design.md)은 새 개발 자료에서 목표 2건과 통제를 결과 전에 고정한다. 기본 off v5의 원문 없는 `selected_full_hit`·`question_text_matches`로 전체 절·서버 질문 일치를 검산한다. 정상 결합 시 인용 복사 초안은 코드 계약이나 action 단계에서 중단된 행의 미생성 초안과 action 요약의 의미 통과를 주장하지 않는다. 기존 모델/결합/게이트/승인·도구는 그대로이며 단일 원인 실패 시 후보를 시작하지 않는다.

P11.1은 [새 혼합 실패 진단](../diagnose-p11-mixed-failures/design.md)에 따라 질문별 상태 오판, action 누락, category 충돌과 최종 HOLD 사유를 별도 개발 자료에서 검산한다. 제품 동작·기본값은 변경하지 않고 P12 승급 근거로 쓰지 않는다.

P11 국소 후보는 [별도 설계](../repair-supported-component-action/design.md)의 지원 하위 action 누락만 재제안한다. 독립 상태·범주·인용 실패는 그대로 HOLD이며 개발 관문은 P12 승급 근거가 아니다.

요구사항 CI-01~CI-06은 `tests/`의 테스트 이름과 `docs/HANDOFF.md`의 실행 명령·결과 파일에 연결한다. OpenSpec CLI strict 검증 결과와 실제 모델·샌드박스 평가 결과를 별도로 기록한다. 결과 없는 체크박스는 완료로 표시하지 않는다.

### P0·P1 안전 보강 계약

CI-03의 초안 검사는 업무 범주가 맞는지에 더해 유효 인용에 없는 숫자·금액·기한·결제/송금 요구를 보수적으로 HOLD한다. 관련 인용에 있는 동일 표현은 이 검사만으로 차단하지 않는다. 이 제한된 결정론적 검사는 초안 전체의 의미상 사실성을 증명하지 않으며, 불확실한 구체적 사실·행동 요구는 사람 검토가 필요한 HOLD다.

CI-05의 성공 확정은 POST 또는 by-key와 후속 GET의 `ticket_id`·`idempotency_key`·`source_inquiry_id`·`category`·`summary`·`draft`·`synthetic=true`가 서버에서 승인 후 구성한 실행 인자와 모두 일치해야 한다. 누락/불일치는 `TICKET_IDENTITY_MISMATCH`와 `EXECUTION_UNCERTAIN`, 추가 POST 0이다. 재조정은 외부 조회 뒤 쓰기 트랜잭션에서 실행 상태를 재확인한 뒤 한 번만 상태·이벤트를 갱신한다. 단일 프로세스 로컬 샌드박스의 같은 키 조회 계약을 기준으로 하며 다중 인스턴스 복구 정책은 포함하지 않는다.

성공 뒤 UI용 live 티켓 조회는 저장된 검증 티켓과 승인 인자에 대해 같은 동일성 필드를 확인한다. 불일치한 live 본문은 반환하지 않고 저장 티켓과 오류 코드를 반환한다.

### P2 평가 증거 계약

짝 비교 전에 각 run의 사례별 JSONL과 요약의 성공·HOLD·타임아웃·티켓·지연 집계를 검산한다. 안전 0건 주장은 사례별 승인 이벤트, HTTP POST, 샌드박스 DB 티켓 관계를 대조한 분모와 함께 남긴다. 불일치한 run은 승급에 사용하지 않는다. 과거 Q2 run은 불변으로 보존한다.

### P3 검색·초안 품질 계약

질문 단위 정답 섹션을 top 3 노출 조건 없이 잠근 별도 합성셋으로 검색 recall@3을 측정한다. 초안 프롬프트 후보는 기본 off 옵션으로만 두고 서버 게이트·승인·도구 실행을 바꾸지 않는다. 새 잠긴 합성 holdout의 같은 사례에서 off/on을 각 1회 실제 모델·샌드박스와 실행하고 사전 기준을 통과할 때만 기본값 승급을 검토한다.

### P8.14 질문별 생성 기본 off 후보

`MODEL_PER_QUESTION`은 합성 복수 질문에서 질문별 top1·단일 질문 응답 스키마의 완전 제안을 순차 호출하고 서버에서 인용 참조/ID와 초안을 결합한다. 하위 제안 하나라도 오류·스키마/질문/카테고리 불일치면 HOLD다. 결합 어댑터가 별도로 전달한 질문별 초안 세그먼트의 정확한 합치기를 게이트가 확인한 뒤 질문마다 해당 유효 인용으로 민감 문장을 검사한다. 모델 JSON이 전달하는 임의 범위 필드는 허용하지 않는다. 원래 게이트·사람 승인·멱등·loopback 샌드박스 경계는 유지하고 후보는 개발 관문 전 기본 off다. 세부 사전 관문은 [P8.14 변경](../compose-per-question-proposals/)을 따른다.

P8.16의 추가 기본 off `MODEL_QUOTE_DRAFT`는 위 서버 결합에서 모델이 해당 질문에 선택한 citation quote를 **원문 그대로** 초안 세그먼트로 사용한다. 게이트는 인용 원문·적용 조건·질문별 민감 문장을 다시 검증한다. 미정의 인용/길이 초과는 HOLD하며 별도 [P8.16 계약](../compose-exact-citation-drafts/)의 개발 관문 전 승급하지 않는다.
