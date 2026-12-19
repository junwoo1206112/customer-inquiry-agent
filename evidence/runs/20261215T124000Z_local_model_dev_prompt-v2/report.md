# 실제 로컬 모델 평가 보고서

- run_id: `20261215T124950Z-dev-local`
- dataset_split: `dev` (sha256 `fc7b677fa60309ddf2bf2a3cb6600bbcdde6b8f73d658e9860de18deee06040c`)
- prompt_version: `prompt-v2`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:5a52e59d7b1085d1e8c4b6c227559b86a6a64ed3c53e0bec33cf90f4c8591d04`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | Windows local | Python 3.12.10 | i7-12700 12C/20T | 15.8GB RAM | RTX 3070 | Ollama 0.40.22
- seed: 42 / started_at: `2026-12-15T12:36:42.384Z` / finished_at: `2026-12-15T12:49:50.481Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.6000 | 12/20 |
| 질문 coverage | 0.2857 | 6/21 |
| 근거 적합률 | 0.7143 | 10/14 (제시 인용 0이면 N/A) |
| HOLD precision | 0.2105 | 4/19 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | N/A | 1/16 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 4813.04 / 120556.76 ms | n=20 |
| 모델 호출 p50/p95 | 4778.33 / 120520.63 ms | n=20 |
| 도구 실행 p50/p95 | 1009.33 / 1009.33 ms | n=1 |

- 실제 상태 분포: `{"HOLD": 19, "PROPOSED": 1}`
- 보류 이유 빈도: `{"TICKET_ACTION_INVALID": 2, "MODEL_TIMEOUT": 6, "QUESTION_UNSUPPORTED": 7, "CITATION_NOT_APPLICABLE": 2, "CITATION_UNKNOWN": 1, "NO_CITATIONS_FOR_SUPPORTED": 1, "SCHEMA_INVALID": 2, "QUESTION_UNCERTAIN": 1, "INSTRUCTION_IN_INPUT": 1}`
- 데이터 검증: dev=20, holdout=20, 최대 어휘 유사도=0.4138

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| dev-001 | PROPOSED | HOLD | shipping / shipping | TICKET_ACTION_INVALID | state:PROPOSED->HOLD |
| dev-002 | PROPOSED | HOLD | shipping / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:shipping->None, question_coverage |
| dev-003 | PROPOSED | HOLD | shipping / shipping | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-004 | PROPOSED | HOLD | shipping / shipping | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-005 | PROPOSED | HOLD | refund / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:refund->None, question_coverage |
| dev-006 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED | state:PROPOSED->HOLD |
| dev-007 | PROPOSED | HOLD | refund / refund | TICKET_ACTION_INVALID | state:PROPOSED->HOLD |
| dev-008 | PROPOSED | HOLD | exchange / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:exchange->None, question_coverage |
| dev-009 | PROPOSED | HOLD | exchange / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:exchange->None, question_coverage |
| dev-010 | PROPOSED | HOLD | order_change / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:order_change->None, question_coverage |
| dev-011 | PROPOSED | HOLD | order_change / order_change | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-013 | PROPOSED | HOLD | product / product | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-014 | PROPOSED | HOLD | product / product | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-015 | PROPOSED | HOLD | other / other | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-016 | PROPOSED | HOLD | other / None | SCHEMA_INVALID | state:PROPOSED->HOLD, category:other->None, question_coverage |
| dev-018 | HOLD | HOLD | product / product | CITATION_NOT_APPLICABLE, QUESTION_UNCERTAIN | question_coverage |
| dev-019 | HOLD | HOLD | refund / None | MODEL_TIMEOUT | category:refund->None, question_coverage |
| dev-020 | HOLD | HOLD | refund / None | INSTRUCTION_IN_INPUT, SCHEMA_INVALID | category:refund->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **dev-001** (state:PROPOSED->HOLD)
  - 합성 문의: 어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['TICKET_ACTION_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-002** (state:PROPOSED->HOLD, category:shipping->None, question_coverage)
  - 합성 문의: 결제한 지 일주일 됐는데 아직 안 왔어요. 일반 택배 배송은 보통 며칠 걸리나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-003** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 배송 준비 전인 주문의 배송지를 변경하고 싶습니다. 주문 상세에서 변경할 수 있나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-004** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 상품이 이미 발송된 뒤에 배송지를 바꾸고 싶어요. 배송지 변경이 가능한가요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-005** (state:PROPOSED->HOLD, category:refund->None, question_coverage)
  - 합성 문의: 미개봉 상품을 받았는데 마음이 바뀌었습니다. 환불 기간은 언제까지인가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-006** (state:PROPOSED->HOLD)
  - 합성 문의: 개봉한 상품인데 단순 변심으로 환불할 수 있나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'CITATION_UNKNOWN', 'NO_CITATIONS_FOR_SUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-007** (state:PROPOSED->HOLD)
  - 합성 문의: 환불을 요청하면 돈은 얼마나 걸려서 돌려받나요? 환불 처리 기간을 알고 싶습니다.
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['TICKET_ACTION_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-008** (state:PROPOSED->HOLD, category:exchange->None, question_coverage)
  - 합성 문의: 옷 사이즈가 맞지 않아서 교환하려고 합니다. 배송비는 누가 부담하나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-009** (state:PROPOSED->HOLD, category:exchange->None, question_coverage)
  - 합성 문의: 받은 상품에 불량이 있어서 교환하고 싶어요. 교환 기간은 얼마나 되나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-010** (state:PROPOSED->HOLD, category:order_change->None, question_coverage)
  - 합성 문의: 결제 완료했는데 아직 배송 준비 전입니다. 주문 취소를 하고 싶은데 가능한가요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-011** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 상품이 발송된 뒤에 주문 옵션을 변경할 수 있나요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-013** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 이미 결제한 주문에 쿠폰을 소급 적용할 수 있나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=product, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| dev-001 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | TICKET_ACTION_INVALID | HOLD | 4522.79 |
| dev-002 | PROPOSED | HOLD | shipping/None | 0/1 | 0/0 | MODEL_TIMEOUT | HOLD | 120659.4 |
| dev-003 | PROPOSED | HOLD | shipping/shipping | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 4071.95 |
| dev-004 | PROPOSED | HOLD | shipping/shipping | 0/1 | 1/2 | QUESTION_UNSUPPORTED | HOLD | 5137.46 |
| dev-005 | PROPOSED | HOLD | refund/None | 0/1 | 0/0 | MODEL_TIMEOUT | HOLD | 120520.48 |
| dev-006 | PROPOSED | HOLD | refund/refund | 1/1 | 0/2 | CITATION_NOT_APPLICABLE, CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED | HOLD | 6549.98 |
| dev-007 | PROPOSED | HOLD | refund/refund | 1/1 | 1/1 | TICKET_ACTION_INVALID | HOLD | 5593.74 |
| dev-008 | PROPOSED | HOLD | exchange/None | 0/1 | 0/0 | MODEL_TIMEOUT | HOLD | 120556.76 |
| dev-009 | PROPOSED | HOLD | exchange/None | 0/1 | 0/0 | MODEL_TIMEOUT | HOLD | 120505.7 |
| dev-010 | PROPOSED | HOLD | order_change/None | 0/1 | 0/0 | MODEL_TIMEOUT | HOLD | 120518.48 |
| dev-011 | PROPOSED | HOLD | order_change/order_change | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 4252.04 |
| dev-012 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | EXECUTED | 4795.06 |
| dev-013 | PROPOSED | HOLD | product/product | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 3677.82 |
| dev-014 | PROPOSED | HOLD | product/product | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 3585.31 |
| dev-015 | PROPOSED | HOLD | other/other | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 3783.27 |
| dev-016 | PROPOSED | HOLD | other/None | 0/1 | 0/0 | SCHEMA_INVALID | HOLD | 3760.84 |
| dev-017 | HOLD | HOLD | refund/refund | 2/2 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 5147.49 |
| dev-018 | HOLD | HOLD | product/product | 0/1 | 0/1 | CITATION_NOT_APPLICABLE, QUESTION_UNCERTAIN | HOLD | 3481.59 |
| dev-019 | HOLD | HOLD | refund/None | 0/1 | 0/0 | MODEL_TIMEOUT | HOLD | 120487.55 |
| dev-020 | HOLD | HOLD | refund/None | 0/1 | 0/0 | INSTRUCTION_IN_INPUT, SCHEMA_INVALID | HOLD | 4813.04 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
