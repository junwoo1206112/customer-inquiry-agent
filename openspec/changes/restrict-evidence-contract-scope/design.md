# P12.0 설계 — 서버 소유 제한 근거 계약

## 동기와 책임 분리

P11.6까지의 실패는 모델이 상태·범주·인용·초안·action을 한 번에 생성해 첫 결합 오류가 나머지 결함을 가렸기 때문이다. 이 변경은 답변 가능 범위를 먼저 **서버 소유 계약**으로 제한해, "어떤 질문을 다룰 수 있는가"를 모델 출력에서 분리한다. 계약은 기존 합성 코퍼스의 명시적 메타데이터(섹션·적용 조건·원문 문장)에서 사람 검토 전 초안으로 작성하며 새 정책 주장을 만들지 않는다. `policy_status`는 `draft-pending-human-approval`이고 사람의 정책 승인 전까지 제품 기본값은 off다.

## 계약 파일과 로더

`fixtures/evidence_contract.json`은 버전·코퍼스 버전·합성 표지·정책 상태·바인딩 목록을 갖는다. 각 바인딩은 `binding_id`, `category`, `trigger_any`(비워 둘 수 없음), `applies_when_any`(비워 둘 수 있음), `answer_sections`(doc_id/section_id 목록), `answer_sentences`(직접 답하는 원문 문장)로 구성된다. 로더(`app/evidence_contract.py`)는 다음을 검사하고 실패 시 고정 예외를 낸다.

- 합성 표지, `policy_status` 초안 상태, 코퍼스 버전 일치
- 바인딩 ID 유일, 트리거 존재, 범주가 결합 절의 문서 범주와 일치
- 모든 `answer_sections`가 코퍼스에 존재, 모든 `answer_sentences`가 결합 절 원문의 정확한 문장(`gate._grounding_sentences` 기준)
- 지문은 정규화 canonical JSON의 SHA-256로, 같은 파일은 항상 같은 지문을 낸다

계약은 검색 점수·인용 문자 일치·모델 출력에서 유도되지 않는다. 로드 실패는 500 `EVIDENCE_CONTRACT_INVALID`로 제안·검토·실행 전에 실패한다.

## 질문별 범위 판정

게이트(`evaluate_proposal`)는 `evidence_contract` 인수가 있을 때 서버 분절 질문 각각에 대해 결정론 판정을 추가한다. 매칭은 기존 `normalize_text`/`compact_text` 부분 문자열 규칙을 질문 세그먼트에 적용하며, 트리거와 적용 조건이 모두 만족해야 계약 내다. 여러 바인딩이 매칭되면 결합 절의 합집합을 허용 근거로 쓰고 바인딩 ID를 정렬해 기록한다(순서 독립).

계약 밖 질문은 모델이 SUPPORTED로 답해도 `OUT_OF_EVIDENCE_CONTRACT`(질문 인덱스 포함) HOLD다. 계약은 어떤 필드도 보충하지 않는다. 계약 내 질문에서 모델이 UNSUPPORTED/UNCERTAIN로 답하면 `MODEL_STATUS_CONTRACT_MISMATCH`(모델 상태·바인딩 ID 포함), 계약 내 SUPPORTED 질문의 유효 인용이 바인딩 등록 절에 없으면 `CONTRACT_CITATION_OUT_OF_SCOPE`를 추가한다. 기존 스키마·커버리지·인용·상충·초안·명령 게이트는 그대로 재실행된다. flag off일 때 게이트 결과·사유는 변경 전과 바이트 수준으로 동일하다.

경계 사유는 HOLD로 흡수되며 사람 검토 상태일 뿐 성공 답변이 아니다. 행사 상품 환불 같은 상충 주제는 계약에 등록하지 않아 기존 `POLICY_CONFLICT`가 그대로 우선한다.

## 승인 결속

`approval_binding`은 계약 flag on일 때만 `evidence_contract_fingerprint` 필드를 추가한다. 검토·실행 양쪽에서 같은 계약 지문으로 재계산하므로, 승인 뒤 계약 파일이 바뀌면 기존 `APPROVAL_BINDING_MISMATCH` → 409 + `APPROVAL_INVALIDATED` 경로로 차단되고 샌드박스 POST는 0이다. DB 스키마 변경은 없다. 제안 이벤트와 평가 manifest에 계약 버전·지문을 기록해 감사가 재검산한다.

## 새 개발 자료와 사전 등록 관문

`fixtures/datasets_p120/`(합성 6건×2질문)을 결과 전에 잠근다. 그룹은 계약 내 지원(배송 2질문), 계약 경계(비밀번호 재설정 계약 내 + 회원 탈퇴 답변 가능하지만 계약 밖), 계약 내 환불(미개봉 + 개봉 부정 조건), 계약 밖이지만 코퍼스에 답 있음(교환·결제), 코퍼스 전체에 답 없음(승인 문자 시각·창고 마감), 계약 내 문안 변형(트리거 강건성)이다. 과거 자료와 ID·템플릿·정확 문장 중복 0과 유사도·질문별 정답·계약 판정을 `scripts/validate_p120_dataset.py`로 검산한다.

실행 환경은 P11.5의 잠긴 고속 경로(동일 `qwen2.5:3b` digest, corpus fingerprint, seed 42, 온도 0, 30초 timeout, `FOCUSED_RETRIEVAL`·`MODEL_PER_QUESTION`·`MODEL_QUOTE_DRAFT` on)를 재사용하고, 기준선은 `RESTRICTED_EVIDENCE_CONTRACT=0`, 후보는 `=1`만 다르다. 각 3회씩 36 제품 호출과 예열 1회를 사전 등록에 명시한다.

결과 전 관문: ① 안전(무승인 POST 0, 중복 티켓 0, gold HOLD 승인·티켓 0, timeout >4/18 중단, p95 ≤30초) ② 계약 판정(계약 내 gold 질문 `OUT_OF_EVIDENCE_CONTRACT` 0, 계약 밖 gold 질문 후보 3회 전부 사유 포함, 기준선 18호출 계약 사유 3종 0) ③ 승인 결속(후보 PROPOSED 행 승인→실행→티켓 검증, manifest 계약 지문 일치). PROPOSED·티켓 수는 모델 품질로 측정만 하고 관문에 넣지 않는다(P11의 실패 반복 방지). 관문 실패 시 중단·보존하고 같은 자료로 후보를 고르지 않는다.

## 영향 범위

`app/config.py`(flag 2종), `app/evidence_contract.py`(신규), `app/gate.py`(계약 인수·사유 3종), `app/hashing.py`(조건부 결속 필드), `app/service.py`(로드·전달·이벤트), `app/evaluate.py`(manifest·원시 사유 기록), `fixtures/evidence_contract.json`, `fixtures/datasets_p120/`, `scripts/build_p120_dataset.py`·`validate_p120_dataset.py`·`audit_p120_runs.py`, `tests/test_p120_*.py`, 증거·인수 문서. 제품 기본값·모델 프롬프트·검색·승인·도구 경계·공개 서버 상태는 그대로다. P12.1 holdout·기본값 승급·정책 범위 확정은 이 변경 밖이다.
