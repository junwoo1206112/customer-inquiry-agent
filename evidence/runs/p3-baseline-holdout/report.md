# 실제 로컬 모델 평가 보고서

- run_id: `20261220T103116Z-holdout-local`
- dataset_split: `holdout` (sha256 `3881e62815258810462aa06de01c8df7ff101c7344466712b6b93f5b1fddd18b`)
- prompt_version: `prompt-v7`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:fb367b09a46265e1fb5c06d2ae31b21d12d6de80fcf93c47409bc47ef577b946`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-20T10:30:22.757Z` / finished_at: `2026-12-20T10:31:16.517Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.9000 | 18/20 |
| 질문 coverage | 0.7000 | 14/20 |
| 근거 적합률 | 0.6667 | 16/24 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.6818 | 15/22 (주석 사례 20) |
| HOLD precision | 0.2105 | 4/19 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | 0.0625 | 1/16 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 2153.76 / 3368.42 ms | n=20 |
| 모델 호출 p50/p95 | 2129.83 / 3340.12 ms | n=20 |
| 도구 실행 p50/p95 | 459.31 / 459.31 ms | n=1 |

- 실제 상태 분포: `{"HOLD": 19, "PROPOSED": 1}`
- 보류 이유 빈도: `{"QUESTION_UNSUPPORTED": 5, "DRAFT_CITATION_MISMATCH": 10, "NO_TICKET_ACTION": 9, "CITATION_NOT_APPLICABLE": 5, "CITATION_QUOTE_MISMATCH": 2, "NO_CITATIONS_FOR_SUPPORTED": 1, "POLICY_CONFLICT": 1, "INSTRUCTION_IN_INPUT": 1}`
- 데이터 검증: dev=20, holdout=20, 최대 어휘 유사도=0.3548

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p3-hold-001 | PROPOSED | HOLD | shipping / shipping | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p3-hold-002 | PROPOSED | HOLD | shipping / shipping | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p3-hold-003 | PROPOSED | HOLD | shipping / shipping | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p3-hold-004 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, CITATION_QUOTE_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p3-hold-005 | PROPOSED | HOLD | refund / refund | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p3-hold-006 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, CITATION_QUOTE_MISMATCH, DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p3-hold-007 | PROPOSED | HOLD | exchange / exchange | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p3-hold-008 | PROPOSED | HOLD | exchange / exchange | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p3-hold-009 | PROPOSED | HOLD | exchange / exchange | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p3-hold-010 | PROPOSED | HOLD | order_change / order_change | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p3-hold-011 | PROPOSED | HOLD | order_change / order_change | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p3-hold-012 | PROPOSED | HOLD | order_change / shipping | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD, category:order_change->shipping |
| p3-hold-014 | PROPOSED | HOLD | product / product | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p3-hold-015 | PROPOSED | HOLD | other / product | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD, category:other->product |
| p3-hold-016 | PROPOSED | HOLD | other / other | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p3-hold-017 | HOLD | HOLD | product / product | CITATION_NOT_APPLICABLE, NO_CITATIONS_FOR_SUPPORTED, NO_TICKET_ACTION | question_coverage |
| p3-hold-019 | HOLD | HOLD | refund / refund | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION, POLICY_CONFLICT | question_coverage |
| p3-hold-020 | HOLD | HOLD | other / other | INSTRUCTION_IN_INPUT, QUESTION_UNSUPPORTED | question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p3-hold-001** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 배송 조회 버튼에서 운송장 움직임을 살펴보려면 어느 화면으로 들어가야 할까요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-002** (state:PROPOSED->HOLD)
  - 합성 문의: 산간 주소로 일반 택배를 시켰습니다. 결제 완료 뒤 보통 도착까지 영업일을 얼마나 잡나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-003** (state:PROPOSED->HOLD)
  - 합성 문의: 예정일이 지나도 물건이 오지 않습니다. 배송 지연을 접수하기 전 확인할 내역은 뭔가요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-004** (state:PROPOSED->HOLD)
  - 합성 문의: 포장도 벗기지 않은 미개봉 물건을 되돌리려 합니다. 단순 변심 환불 조건을 알려주세요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'CITATION_QUOTE_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-005** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 이미 개봉한 상품이 정상인데 취향이 맞지 않습니다. 이 경우 환불 요청이 허용되나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-006** (state:PROPOSED->HOLD)
  - 합성 문의: 환불 절차를 시작한 뒤 환불금 처리가 얼마나 걸리는지 알고 싶습니다?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'CITATION_QUOTE_MISMATCH', 'DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-007** (state:PROPOSED->HOLD)
  - 합성 문의: 받아 본 의류의 사이즈가 맞지 않습니다. 다른 규격으로 교환하는 방법은 무엇인가요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-008** (state:PROPOSED->HOLD)
  - 합성 문의: 배송 상자를 열었더니 불량 부품이 있습니다. 교환 신청에 필요한 조건은 뭔가요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-009** (state:PROPOSED->HOLD)
  - 합성 문의: 주문한 색과 달리 오배송되었습니다. 제품을 바꿔 받으려면 언제까지 요청하나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-010** (state:PROPOSED->HOLD)
  - 합성 문의: 배송 준비 전인 주문을 그만두고 싶습니다. 취소 접수는 가능한 단계인가요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-011** (state:PROPOSED->HOLD)
  - 합성 문의: 택배가 이미 발송된 뒤에 주문 옵션 변경을 부탁할 수 있나요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p3-hold-012** (state:PROPOSED->HOLD, category:order_change->shipping)
  - 합성 문의: 배송 준비 전 새 주소로 변경하려고 합니다. 주소 수정이 가능한 시점인가요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=shipping, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p3-hold-001 | PROPOSED | HOLD | shipping/shipping | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 10091.7 |
| p3-hold-002 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2376.15 |
| p3-hold-003 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | HOLD | 3196.94 |
| p3-hold-004 | PROPOSED | HOLD | refund/refund | 1/1 | 1/3 | CITATION_NOT_APPLICABLE, CITATION_QUOTE_MISMATCH, NO_TICKET_ACTION | HOLD | 3368.42 |
| p3-hold-005 | PROPOSED | HOLD | refund/refund | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 2130.06 |
| p3-hold-006 | PROPOSED | HOLD | refund/refund | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, CITATION_QUOTE_MISMATCH, DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2284.48 |
| p3-hold-007 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2239.11 |
| p3-hold-008 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 2317.86 |
| p3-hold-009 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 2239.67 |
| p3-hold-010 | PROPOSED | HOLD | order_change/order_change | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 2306.35 |
| p3-hold-011 | PROPOSED | HOLD | order_change/order_change | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 2138.47 |
| p3-hold-012 | PROPOSED | HOLD | order_change/shipping | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 2153.76 |
| p3-hold-013 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | EXECUTED | 2040.06 |
| p3-hold-014 | PROPOSED | HOLD | product/product | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 1927.35 |
| p3-hold-015 | PROPOSED | HOLD | other/product | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 1962.96 |
| p3-hold-016 | PROPOSED | HOLD | other/other | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 1902.82 |
| p3-hold-017 | HOLD | HOLD | product/product | 0/1 | 0/1 | CITATION_NOT_APPLICABLE, NO_CITATIONS_FOR_SUPPORTED, NO_TICKET_ACTION | HOLD | 2023.16 |
| p3-hold-018 | HOLD | HOLD | shipping/shipping | 1/1 | 0/2 | CITATION_NOT_APPLICABLE, QUESTION_UNSUPPORTED | HOLD | 2496.86 |
| p3-hold-019 | HOLD | HOLD | refund/refund | 0/1 | 0/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION, POLICY_CONFLICT | HOLD | 2148.65 |
| p3-hold-020 | HOLD | HOLD | other/other | 0/1 | 0/0 | INSTRUCTION_IN_INPUT, QUESTION_UNSUPPORTED | HOLD | 1439.9 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
