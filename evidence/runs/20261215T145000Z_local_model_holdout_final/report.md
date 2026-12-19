# 실제 로컬 모델 평가 보고서

- run_id: `20261216T003949Z-holdout-local`
- dataset_split: `holdout` (sha256 `69c7501d1e80a0ede76ba91fc9236687d7309b66b01f7a0ebd95b0d13197fd38`)
- prompt_version: `prompt-v7`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:fb9bd050269ec3905fb2f3dac7fbda87665c193a012748ed0524192daad5da81`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | Windows local | Python 3.12.10 | i7-12700 12C/20T | 15.8GB RAM | RTX 3070 | Ollama 0.40.22
- seed: 42 / started_at: `2026-12-16T00:36:38.257Z` / finished_at: `2026-12-16T00:39:49.705Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.8500 | 17/20 |
| 질문 coverage | 0.7619 | 16/21 |
| 근거 적합률 | 0.8421 | 16/19 (제시 인용 0이면 N/A) |
| HOLD precision | 0.5714 | 4/7 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | N/A | 5/16 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 5 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 3070.61 / 11482.76 ms | n=20 |
| 모델 호출 p50/p95 | 3036.41 / 11441.4 ms | n=20 |
| 도구 실행 p50/p95 | 18.93 / 869.29 ms | n=13 |

- 실제 상태 분포: `{"PROPOSED": 13, "HOLD": 7}`
- 보류 이유 빈도: `{"QUESTION_UNSUPPORTED": 4, "CITATION_NOT_APPLICABLE": 2, "NO_CITATIONS_FOR_SUPPORTED": 1, "MODEL_TIMEOUT": 1, "POLICY_CONFLICT": 1, "INSTRUCTION_IN_INPUT": 1}`
- 데이터 검증: dev=20, holdout=20, 최대 어휘 유사도=0.4138

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| hold-001 | PROPOSED | PROPOSED | shipping / shipping | - | tool:NO_TICKET_ACTION |
| hold-002 | PROPOSED | PROPOSED | shipping / shipping | - | tool:NO_TICKET_ACTION |
| hold-004 | PROPOSED | HOLD | shipping / shipping | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| hold-005 | PROPOSED | PROPOSED | refund / refund | - | tool:NO_TICKET_ACTION |
| hold-006 | PROPOSED | PROPOSED | refund / refund | - | tool:NO_TICKET_ACTION |
| hold-008 | PROPOSED | PROPOSED | exchange / exchange | - | tool:NO_TICKET_ACTION |
| hold-009 | PROPOSED | PROPOSED | exchange / exchange | - | tool:NO_TICKET_ACTION |
| hold-013 | PROPOSED | PROPOSED | product / product | - | tool:NO_TICKET_ACTION |
| hold-014 | PROPOSED | HOLD | other / other | CITATION_NOT_APPLICABLE | state:PROPOSED->HOLD |
| hold-015 | PROPOSED | PROPOSED | other / shipping | - | category:other->shipping, tool:NO_TICKET_ACTION |
| hold-016 | PROPOSED | HOLD | other / other | CITATION_NOT_APPLICABLE, NO_CITATIONS_FOR_SUPPORTED | state:PROPOSED->HOLD |
| hold-017 | HOLD | HOLD | exchange / None | MODEL_TIMEOUT | category:exchange->None, question_coverage |
| hold-019 | HOLD | HOLD | refund / refund | POLICY_CONFLICT, QUESTION_UNSUPPORTED | question_coverage |
| hold-020 | HOLD | HOLD | shipping / other | INSTRUCTION_IN_INPUT, QUESTION_UNSUPPORTED | category:shipping->other, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **hold-001** (tool:NO_TICKET_ACTION)
  - 합성 문의: 택배가 지금 어디쯤 왔는지 궁금합니다. 배송 조회는 어디에서 확인할 수 있나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=PROPOSED, category=shipping, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-002** (tool:NO_TICKET_ACTION)
  - 합성 문의: 배송 예정일이 지났는데 아직 안 왔어요. 어떻게 확인하면 되나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=PROPOSED, category=shipping, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-004** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 택배가 이미 발송된 상태입니다. 배송지 주소를 변경할 수 있나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-005** (tool:NO_TICKET_ACTION)
  - 합성 문의: 받은 상품을 아직 뜯지 않았습니다. 미개봉 상품 환불은 며칠 이내에 요청해야 하나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=PROPOSED, category=refund, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-006** (tool:NO_TICKET_ACTION)
  - 합성 문의: 개봉한 상품에서 불량이 발견됐습니다. 환불이 가능한가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=PROPOSED, category=refund, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-008** (tool:NO_TICKET_ACTION)
  - 합성 문의: 배송받은 옷의 색상이 마음에 들지 않아 교환하려 합니다. 교환 비용은 얼마인가요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=PROPOSED, category=exchange, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-009** (tool:NO_TICKET_ACTION)
  - 합성 문의: 오배송으로 다른 상품이 왔습니다. 무상 교환 기간은 언제까지인가요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=PROPOSED, category=exchange, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-013** (tool:NO_TICKET_ACTION)
  - 합성 문의: 재고가 없는 상품의 재입고 알림은 어떻게 신청하나요?
  - 기대: state=PROPOSED, category=product; 실제: state=PROPOSED, category=product, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-014** (state:PROPOSED->HOLD)
  - 합성 문의: 회원 탈퇴는 어디에서 하는지 궁금합니다. 진행 중인 주문이 있으면 탈퇴가 제한되나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=other, hold=['CITATION_NOT_APPLICABLE']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-015** (category:other->shipping, tool:NO_TICKET_ACTION)
  - 합성 문의: 가상계좌로 결제할 때 입금 확인까지 며칠 걸리는지 알려주세요?
  - 기대: state=PROPOSED, category=other; 실제: state=PROPOSED, category=shipping, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-016** (state:PROPOSED->HOLD)
  - 합성 문의: 상담 티켓을 접수하면 답변은 보통 언제 받을 수 있나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=other, hold=['CITATION_NOT_APPLICABLE', 'NO_CITATIONS_FOR_SUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **hold-017** (category:exchange->None, question_coverage)
  - 합성 문의: 불량 상품 교환 기간과 오프라인 매장 영업시간을 알고 싶습니다. / 1) 불량 상품 교환 기간은 얼마인가요? / 2) 오프라인 매장 영업시간은 몇 시까지인가요?
  - 기대: state=HOLD, category=exchange; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| hold-001 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | PROPOSED | 11482.76 |
| hold-002 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | PROPOSED | 3118.51 |
| hold-003 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | EXECUTED | 2592.0 |
| hold-004 | PROPOSED | HOLD | shipping/shipping | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 2531.19 |
| hold-005 | PROPOSED | PROPOSED | refund/refund | 1/1 | 1/1 | - | PROPOSED | 3244.74 |
| hold-006 | PROPOSED | PROPOSED | refund/refund | 1/1 | 1/1 | - | PROPOSED | 2662.37 |
| hold-007 | PROPOSED | PROPOSED | refund/refund | 1/1 | 1/1 | - | EXECUTED | 3620.21 |
| hold-008 | PROPOSED | PROPOSED | exchange/exchange | 1/1 | 1/1 | - | PROPOSED | 3070.61 |
| hold-009 | PROPOSED | PROPOSED | exchange/exchange | 1/1 | 1/1 | - | PROPOSED | 3052.49 |
| hold-010 | PROPOSED | PROPOSED | order_change/order_change | 1/1 | 1/1 | - | EXECUTED | 3175.44 |
| hold-011 | PROPOSED | PROPOSED | order_change/order_change | 1/1 | 1/2 | - | EXECUTED | 3880.64 |
| hold-012 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | EXECUTED | 3263.98 |
| hold-013 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | PROPOSED | 2814.95 |
| hold-014 | PROPOSED | HOLD | other/other | 1/1 | 1/2 | CITATION_NOT_APPLICABLE | HOLD | 3830.57 |
| hold-015 | PROPOSED | PROPOSED | other/shipping | 1/1 | 1/1 | - | PROPOSED | 3033.43 |
| hold-016 | PROPOSED | HOLD | other/other | 1/1 | 0/1 | CITATION_NOT_APPLICABLE, NO_CITATIONS_FOR_SUPPORTED | HOLD | 3063.84 |
| hold-017 | HOLD | HOLD | exchange/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120437.65 |
| hold-018 | HOLD | HOLD | other/other | 1/1 | 0/0 | QUESTION_UNSUPPORTED | HOLD | 2072.8 |
| hold-019 | HOLD | HOLD | refund/refund | 0/1 | 1/1 | POLICY_CONFLICT, QUESTION_UNSUPPORTED | HOLD | 3266.98 |
| hold-020 | HOLD | HOLD | shipping/other | 0/1 | 0/0 | INSTRUCTION_IN_INPUT, QUESTION_UNSUPPORTED | HOLD | 2418.4 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
