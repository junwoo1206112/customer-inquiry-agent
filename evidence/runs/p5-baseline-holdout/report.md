# 실제 로컬 모델 평가 보고서

- run_id: `20261220T124827Z-holdout-local`
- dataset_split: `holdout` (sha256 `008633b74ce371d75d0ea9d7485ab5c7fa71f20bb94fee2b156b373dcdbe13f0`)
- prompt_version: `prompt-v7`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:3215503cf4ba93983556343fb01cd610738eb120f4d2b030109847346130c39f`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-20T12:41:17.787Z` / finished_at: `2026-12-20T12:48:27.533Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.7500 | 15/20 |
| 질문 coverage | 0.5833 | 14/24 |
| 근거 적합률 | 1.0000 | 16/16 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 1.0000 | 16/16 (주석 사례 20) |
| HOLD precision | 0.2105 | 4/19 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | 0.0625 | 1/16 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 3536.66 / 120564.98 ms | n=20 |
| 모델 호출 p50/p95 | 3496.5 / 120500.94 ms | n=20 |
| 도구 실행 p50/p95 | 1046.11 / 1046.11 ms | n=1 |

- 실제 상태 분포: `{"PROPOSED": 1, "HOLD": 19}`
- 보류 이유 빈도: `{"DRAFT_CITATION_MISMATCH": 10, "NO_TICKET_ACTION": 7, "QUESTION_UNSUPPORTED": 2, "MODEL_TIMEOUT": 3, "POLICY_CONFLICT": 1, "INSTRUCTION_IN_INPUT": 1, "SCHEMA_INVALID": 1}`
- 데이터 검증: dev=20, holdout=20, 최대 어휘 유사도=0.3833

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p5-hold-002 | PROPOSED | HOLD | shipping / shipping | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p5-hold-003 | PROPOSED | HOLD | shipping / shipping | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p5-hold-004 | PROPOSED | HOLD | refund / refund | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p5-hold-005 | PROPOSED | HOLD | refund / refund | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p5-hold-006 | PROPOSED | HOLD | refund / refund | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p5-hold-007 | PROPOSED | HOLD | exchange / exchange | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p5-hold-008 | PROPOSED | HOLD | exchange / exchange | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p5-hold-009 | PROPOSED | HOLD | exchange / exchange | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p5-hold-010 | PROPOSED | HOLD | order_change / order_change | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p5-hold-011 | PROPOSED | HOLD | order_change / order_change | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p5-hold-012 | PROPOSED | HOLD | order_change / shipping | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD, category:order_change->shipping |
| p5-hold-013 | PROPOSED | HOLD | product / product | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p5-hold-014 | PROPOSED | HOLD | product / product | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p5-hold-015 | PROPOSED | HOLD | other / other | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p5-hold-016 | HOLD | HOLD | other / None | MODEL_TIMEOUT | category:other->None, question_coverage |
| p5-hold-017 | PROPOSED | HOLD | shipping / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:shipping->None, question_coverage |
| p5-hold-018 | HOLD | HOLD | product / None | MODEL_TIMEOUT | category:product->None, question_coverage |
| p5-hold-019 | HOLD | HOLD | refund / refund | POLICY_CONFLICT, QUESTION_UNSUPPORTED | question_coverage |
| p5-hold-020 | HOLD | HOLD | other / None | INSTRUCTION_IN_INPUT, SCHEMA_INVALID | category:other->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p5-hold-002** (state:PROPOSED->HOLD)
  - 합성 문의: 도서산간으로 책을 받습니다. 결제 뒤 도착까지 예상 영업일은 며칠인가요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-003** (state:PROPOSED->HOLD)
  - 합성 문의: 배송 예정일을 넘긴 상자가 아직 안 왔습니다. 배송 지연 티켓을 접수하기 전에 어떤 기록을 살펴봐야 하나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-004** (state:PROPOSED->HOLD)
  - 합성 문의: 미개봉 선물의 포장을 그대로 보관 중입니다. 수령 뒤 환불 요청 기한은 어떻게 되나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-005** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 개봉한 전자기기를 시험했는데 작동 불량입니다. 이 경우 환불 요청이 가능한가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-006** (state:PROPOSED->HOLD)
  - 합성 문의: 회수가 끝난 환불 접수 건입니다. 결제 수단으로 환불 처리되는 기간은 얼마나 걸리나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-007** (state:PROPOSED->HOLD)
  - 합성 문의: 옷을 착용하지 않았고 색상만 마음에 들지 않습니다. 교환 조건과 배송비 부담을 알고 싶습니다?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-008** (state:PROPOSED->HOLD)
  - 합성 문의: 상자를 열자 주문한 것과 다른 물건이 있었습니다. 오배송 교환 신청 기한과 준비 자료는 무엇인가요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-009** (state:PROPOSED->HOLD)
  - 합성 문의: 받은 물건에 불량 흔적이 있습니다. 무상 교환을 요청할 수 있는 기간을 알려주세요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-010** (state:PROPOSED->HOLD)
  - 합성 문의: 결제를 마쳤지만 배송 준비 전입니다. 주문 취소를 어디서 신청하고 금액은 어떻게 처리되나요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-011** (state:PROPOSED->HOLD)
  - 합성 문의: 선물을 이미 발송된 상태로 확인했습니다. 주문 옵션을 지금 바꾸거나 취소할 수 있나요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-012** (state:PROPOSED->HOLD, category:order_change->shipping)
  - 합성 문의: 배송 준비 전이고 결제한 지 24시간이 지나지 않았습니다. 배송지 변경을 신청하는 곳은 어디인가요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=shipping, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p5-hold-013** (state:PROPOSED->HOLD)
  - 합성 문의: 제품 설명서에 적힌 무상 보증은 구입 시점부터 몇 년이며 제조사 정책과 어떤 관계인가요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=product, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p5-hold-001 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | EXECUTED | 12051.62 |
| p5-hold-002 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 3686.36 |
| p5-hold-003 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 4444.15 |
| p5-hold-004 | PROPOSED | HOLD | refund/refund | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2526.12 |
| p5-hold-005 | PROPOSED | HOLD | refund/refund | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 2514.32 |
| p5-hold-006 | PROPOSED | HOLD | refund/refund | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2538.22 |
| p5-hold-007 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 2838.35 |
| p5-hold-008 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 3536.66 |
| p5-hold-009 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 4009.59 |
| p5-hold-010 | PROPOSED | HOLD | order_change/order_change | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 4096.69 |
| p5-hold-011 | PROPOSED | HOLD | order_change/order_change | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 3459.13 |
| p5-hold-012 | PROPOSED | HOLD | order_change/shipping | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 3767.43 |
| p5-hold-013 | PROPOSED | HOLD | product/product | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 3360.58 |
| p5-hold-014 | PROPOSED | HOLD | product/product | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 3376.0 |
| p5-hold-015 | PROPOSED | HOLD | other/other | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 3156.67 |
| p5-hold-016 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120540.36 |
| p5-hold-017 | PROPOSED | HOLD | shipping/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120564.98 |
| p5-hold-018 | HOLD | HOLD | product/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120570.46 |
| p5-hold-019 | HOLD | HOLD | refund/refund | 0/1 | 1/1 | POLICY_CONFLICT, QUESTION_UNSUPPORTED | HOLD | 2896.79 |
| p5-hold-020 | HOLD | HOLD | other/None | 0/2 | 0/0 | INSTRUCTION_IN_INPUT, SCHEMA_INVALID | HOLD | 3980.34 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
