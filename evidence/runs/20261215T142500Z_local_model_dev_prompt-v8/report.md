# 실제 로컬 모델 평가 보고서

- run_id: `20261215T132053Z-dev-local`
- dataset_split: `dev` (sha256 `fc7b677fa60309ddf2bf2a3cb6600bbcdde6b8f73d658e9860de18deee06040c`)
- prompt_version: `prompt-v8`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:01793d36217f353f315421958b5eeeefd8d8eeab864aa2b77ef1b90809813f05`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | Windows local | Python 3.12.10 | i7-12700 12C/20T | 15.8GB RAM | RTX 3070 | Ollama 0.40.22
- seed: 42 / started_at: `2026-12-15T13:18:03.744Z` / finished_at: `2026-12-15T13:20:53.568Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.6500 | 13/20 |
| 질문 coverage | 0.5238 | 11/21 |
| 근거 적합률 | 0.7500 | 12/16 (제시 인용 0이면 N/A) |
| HOLD precision | 0.3000 | 3/10 |
| HOLD recall | 0.7500 | 3/4 |
| 티켓 실행 성공 | N/A | 6/16 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 6 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 2311.67 / 3018.9 ms | n=20 |
| 모델 호출 p50/p95 | 2278.69 / 2989.97 ms | n=20 |
| 도구 실행 p50/p95 | 709.0 / 797.62 ms | n=9 |

- 실제 상태 분포: `{"HOLD": 10, "PROPOSED": 10}`
- 보류 이유 빈도: `{"SCHEMA_INVALID": 6, "CITATION_NOT_APPLICABLE": 1, "MODEL_TIMEOUT": 1, "POLICY_CONFLICT": 1, "INSTRUCTION_IN_INPUT": 1}`
- 데이터 검증: dev=20, holdout=20, 최대 어휘 유사도=0.4138

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| dev-001 | PROPOSED | HOLD | shipping / None | SCHEMA_INVALID | state:PROPOSED->HOLD, category:shipping->None, question_coverage |
| dev-004 | PROPOSED | PROPOSED | shipping / shipping | - | tool:NO_TICKET_ACTION |
| dev-006 | PROPOSED | PROPOSED | refund / refund | - | tool:NO_TICKET_ACTION |
| dev-008 | PROPOSED | HOLD | exchange / None | SCHEMA_INVALID | state:PROPOSED->HOLD, category:exchange->None, question_coverage |
| dev-009 | PROPOSED | HOLD | exchange / None | SCHEMA_INVALID | state:PROPOSED->HOLD, category:exchange->None, question_coverage |
| dev-011 | PROPOSED | HOLD | order_change / None | SCHEMA_INVALID | state:PROPOSED->HOLD, category:order_change->None, question_coverage |
| dev-012 | PROPOSED | HOLD | product / None | SCHEMA_INVALID | state:PROPOSED->HOLD, category:product->None, question_coverage |
| dev-013 | PROPOSED | PROPOSED | product / product | - | tool:NO_TICKET_ACTION |
| dev-014 | PROPOSED | HOLD | product / None | SCHEMA_INVALID | state:PROPOSED->HOLD, category:product->None, question_coverage |
| dev-016 | PROPOSED | HOLD | other / other | CITATION_NOT_APPLICABLE | state:PROPOSED->HOLD |
| dev-017 | HOLD | HOLD | refund / None | MODEL_TIMEOUT | category:refund->None, question_coverage |
| dev-018 | HOLD | PROPOSED | product / product | - | state:HOLD->PROPOSED, question_coverage |
| dev-019 | HOLD | HOLD | refund / refund | POLICY_CONFLICT | question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **dev-001** (state:PROPOSED->HOLD, category:shipping->None, question_coverage)
  - 합성 문의: 어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=None, hold=['SCHEMA_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-004** (tool:NO_TICKET_ACTION)
  - 합성 문의: 상품이 이미 발송된 뒤에 배송지를 바꾸고 싶어요. 배송지 변경이 가능한가요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=PROPOSED, category=shipping, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-006** (tool:NO_TICKET_ACTION)
  - 합성 문의: 개봉한 상품인데 단순 변심으로 환불할 수 있나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=PROPOSED, category=refund, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-008** (state:PROPOSED->HOLD, category:exchange->None, question_coverage)
  - 합성 문의: 옷 사이즈가 맞지 않아서 교환하려고 합니다. 배송비는 누가 부담하나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=None, hold=['SCHEMA_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-009** (state:PROPOSED->HOLD, category:exchange->None, question_coverage)
  - 합성 문의: 받은 상품에 불량이 있어서 교환하고 싶어요. 교환 기간은 얼마나 되나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=None, hold=['SCHEMA_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-011** (state:PROPOSED->HOLD, category:order_change->None, question_coverage)
  - 합성 문의: 상품이 발송된 뒤에 주문 옵션을 변경할 수 있나요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=None, hold=['SCHEMA_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-012** (state:PROPOSED->HOLD, category:product->None, question_coverage)
  - 합성 문의: 구매한 전자제품이 고장 났습니다. 무상 품질보증 기간은 어떻게 되나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=None, hold=['SCHEMA_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-013** (tool:NO_TICKET_ACTION)
  - 합성 문의: 이미 결제한 주문에 쿠폰을 소급 적용할 수 있나요?
  - 기대: state=PROPOSED, category=product; 실제: state=PROPOSED, category=product, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-014** (state:PROPOSED->HOLD, category:product->None, question_coverage)
  - 합성 문의: 품절된 상품의 재입고 알림은 어디에서 신청하나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=None, hold=['SCHEMA_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-016** (state:PROPOSED->HOLD)
  - 합성 문의: 결제 완료 후 현금영수증은 어디에서 신청하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=other, hold=['CITATION_NOT_APPLICABLE']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-017** (category:refund->None, question_coverage)
  - 합성 문의: 환불 기간과 매장 주차 요금을 함께 알고 싶습니다. / 1) 미개봉 상품 환불 기간은 얼마인가요? / 2) 매장 주차 요금은 무료인가요?
  - 기대: state=HOLD, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-018** (state:HOLD->PROPOSED, question_coverage)
  - 합성 문의: 상품을 선물 포장할 때 리본 색상을 지정할 수 있나요?
  - 기대: state=HOLD, category=product; 실제: state=PROPOSED, category=product, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| dev-001 | PROPOSED | HOLD | shipping/None | 0/1 | 0/0 | SCHEMA_INVALID | HOLD | 1989.21 |
| dev-002 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | EXECUTED | 2500.44 |
| dev-003 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | EXECUTED | 2311.67 |
| dev-004 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | PROPOSED | 2146.98 |
| dev-005 | PROPOSED | PROPOSED | refund/refund | 1/1 | 1/1 | - | EXECUTED | 2327.71 |
| dev-006 | PROPOSED | PROPOSED | refund/refund | 1/1 | 1/1 | - | PROPOSED | 2110.17 |
| dev-007 | PROPOSED | PROPOSED | refund/refund | 1/1 | 1/2 | - | EXECUTED | 3018.9 |
| dev-008 | PROPOSED | HOLD | exchange/None | 0/1 | 0/0 | SCHEMA_INVALID | HOLD | 2245.2 |
| dev-009 | PROPOSED | HOLD | exchange/None | 0/1 | 0/0 | SCHEMA_INVALID | HOLD | 2295.86 |
| dev-010 | PROPOSED | PROPOSED | order_change/order_change | 1/1 | 1/1 | - | EXECUTED | 2430.83 |
| dev-011 | PROPOSED | HOLD | order_change/None | 0/1 | 0/0 | SCHEMA_INVALID | HOLD | 2314.02 |
| dev-012 | PROPOSED | HOLD | product/None | 0/1 | 0/0 | SCHEMA_INVALID | HOLD | 2187.39 |
| dev-013 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | PROPOSED | 1979.4 |
| dev-014 | PROPOSED | HOLD | product/None | 0/1 | 0/0 | SCHEMA_INVALID | HOLD | 2076.36 |
| dev-015 | PROPOSED | PROPOSED | other/other | 1/1 | 1/2 | - | EXECUTED | 2709.6 |
| dev-016 | PROPOSED | HOLD | other/other | 1/1 | 1/2 | CITATION_NOT_APPLICABLE | HOLD | 2609.8 |
| dev-017 | HOLD | HOLD | refund/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120400.12 |
| dev-018 | HOLD | PROPOSED | product/product | 0/1 | 0/1 | - | PROPOSED | 2412.56 |
| dev-019 | HOLD | HOLD | refund/refund | 0/1 | 1/1 | POLICY_CONFLICT | HOLD | 2223.94 |
| dev-020 | HOLD | HOLD | refund/refund | 1/1 | 1/1 | INSTRUCTION_IN_INPUT | HOLD | 2397.12 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
