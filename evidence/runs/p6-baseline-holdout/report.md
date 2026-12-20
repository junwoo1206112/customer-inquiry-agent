# 실제 로컬 모델 평가 보고서

- run_id: `20261220T132357Z-holdout-local`
- dataset_split: `holdout` (sha256 `4de2f064cdb8e0f43ca1205c8e74bd7a78f10232cae3443603dcf75a9ef8c727`)
- prompt_version: `prompt-v7`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:b7a02d146a4ded818808a9bac35eb8148c832ba386cd447556af4c170d76dab5`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-20T13:16:59.101Z` / finished_at: `2026-12-20T13:23:57.806Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.7500 | 15/20 |
| 질문 coverage | 0.5000 | 13/26 |
| 근거 적합률 | 0.8095 | 17/21 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.6538 | 17/26 (주석 사례 20) |
| HOLD precision | 0.2353 | 4/17 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | 0.1875 | 3/16 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 3 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 2739.45 / 120248.34 ms | n=20 |
| 모델 호출 p50/p95 | 2700.13 / 120230.63 ms | n=20 |
| 도구 실행 p50/p95 | 947.16 / 952.42 ms | n=3 |

- 실제 상태 분포: `{"HOLD": 17, "PROPOSED": 3}`
- 보류 이유 빈도: `{"NO_TICKET_ACTION": 5, "DRAFT_CITATION_MISMATCH": 6, "QUESTION_UNSUPPORTED": 4, "CITATION_NOT_APPLICABLE": 2, "SCHEMA_INVALID": 1, "MODEL_TIMEOUT": 3, "POLICY_CONFLICT": 1, "INSTRUCTION_IN_INPUT": 1, "QUESTION_COVERAGE_MISMATCH": 1}`
- 데이터 검증: dev=20, holdout=20, 최대 어휘 유사도=0.1644

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p6-hold-001 | PROPOSED | HOLD | shipping / shipping | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p6-hold-002 | PROPOSED | HOLD | shipping / shipping | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p6-hold-004 | PROPOSED | HOLD | order_change / shipping | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD, category:order_change->shipping |
| p6-hold-005 | PROPOSED | HOLD | shipping / shipping | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p6-hold-006 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p6-hold-007 | PROPOSED | HOLD | refund / refund | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p6-hold-008 | PROPOSED | HOLD | refund / refund | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p6-hold-009 | PROPOSED | HOLD | exchange / exchange | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p6-hold-011 | PROPOSED | HOLD | order_change / None | SCHEMA_INVALID | state:PROPOSED->HOLD, category:order_change->None, question_coverage |
| p6-hold-012 | PROPOSED | HOLD | order_change / order_change | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p6-hold-013 | PROPOSED | HOLD | product / product | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p6-hold-015 | PROPOSED | HOLD | other / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p6-hold-016 | PROPOSED | HOLD | other / other | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p6-hold-017 | HOLD | HOLD | exchange / None | MODEL_TIMEOUT | category:exchange->None, question_coverage |
| p6-hold-019 | HOLD | HOLD | other / other | INSTRUCTION_IN_INPUT, QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | question_coverage |
| p6-hold-020 | HOLD | HOLD | product / None | MODEL_TIMEOUT | category:product->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p6-hold-001** (state:PROPOSED->HOLD)
  - 합성 문의: 친구에게 보낼 택배를 기다리는 중입니다. 주문 내역에서 운송장 조회로 이동하는 경로를 설명해 주시겠어요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-002** (state:PROPOSED->HOLD)
  - 합성 문의: 제주 지역으로 발송된 소포를 받을 예정입니다. 결제 이후 안내되는 도착까지 며칠를 확인하고 싶어요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-004** (state:PROPOSED->HOLD, category:order_change->shipping)
  - 합성 문의: 주문 접수 후 아직 배송 준비 전이고 결제 뒤 하루가 지나지 않았습니다. 받는 주소를 고치는 절차가 있습니까?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=shipping, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-005** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 소포가 이미 출발했습니다. 발송 뒤 배송지 수정이 가능한지 정책을 알려주시겠어요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-006** (state:PROPOSED->HOLD)
  - 합성 문의: 미개봉 상태로 봉인된 채 보관한 선물을 반품하려 합니다. 수령 후 미개봉 물품의 환불 신청 가능 기간은 얼마인가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-007** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 포장을 개봉해 사용해 본 물건이 마음에 들지 않습니다. 단순 변심 환불이 허용되는지 확인해 주세요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-008** (state:PROPOSED->HOLD)
  - 합성 문의: 반송 물품 검수가 완료된 것으로 표시됩니다. 환불금이 원래 결제 수단에 반영되기까지 어떤 절차를 거치나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-009** (state:PROPOSED->HOLD)
  - 합성 문의: 미사용 재킷의 색상을 바꾸고 싶습니다. 색상 교환 시 적용되는 조건을 안내해 주실래요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-011** (state:PROPOSED->HOLD, category:order_change->None, question_coverage)
  - 합성 문의: 배송 준비 표시가 뜨기 전입니다. 이미 결제한 주문을 취소하면 결제액은 어떻게 처리됩니까?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=None, hold=['SCHEMA_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-012** (state:PROPOSED->HOLD)
  - 합성 문의: 택배가 발송된 뒤 옵션을 바꾸려 합니다. 발송 후 주문 내용 변경이 허용되는지 궁금해요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-013** (state:PROPOSED->HOLD)
  - 합성 문의: 보관 중인 전자 기기의 보증서를 확인합니다. 구매 시점부터 적용되는 무상 보증 안내를 받을 수 있나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=product, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p6-hold-015** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 무통장 입금을 선택하려 합니다. 지원하는 결제 수단에는 어떤 것들이 포함되나요? 그리고 현금영수증 발급은 어느 화면에서 신청하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p6-hold-001 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 7674.89 |
| p6-hold-002 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 3118.72 |
| p6-hold-003 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | EXECUTED | 2739.45 |
| p6-hold-004 | PROPOSED | HOLD | order_change/shipping | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 2717.6 |
| p6-hold-005 | PROPOSED | HOLD | shipping/shipping | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 2402.81 |
| p6-hold-006 | PROPOSED | HOLD | refund/refund | 1/1 | 1/3 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | HOLD | 3646.95 |
| p6-hold-007 | PROPOSED | HOLD | refund/refund | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 2694.44 |
| p6-hold-008 | PROPOSED | HOLD | refund/refund | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2766.19 |
| p6-hold-009 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2682.31 |
| p6-hold-010 | PROPOSED | PROPOSED | exchange/exchange | 1/1 | 1/1 | - | EXECUTED | 2871.18 |
| p6-hold-011 | PROPOSED | HOLD | order_change/None | 0/1 | 0/0 | SCHEMA_INVALID | HOLD | 2651.66 |
| p6-hold-012 | PROPOSED | HOLD | order_change/order_change | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 2667.51 |
| p6-hold-013 | PROPOSED | HOLD | product/product | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 2371.58 |
| p6-hold-014 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | EXECUTED | 2593.85 |
| p6-hold-015 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120519.95 |
| p6-hold-016 | PROPOSED | HOLD | other/other | 0/2 | 2/3 | QUESTION_UNSUPPORTED | HOLD | 3999.64 |
| p6-hold-017 | HOLD | HOLD | exchange/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120245.0 |
| p6-hold-018 | HOLD | HOLD | refund/refund | 2/2 | 2/3 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, POLICY_CONFLICT | HOLD | 4801.75 |
| p6-hold-019 | HOLD | HOLD | other/other | 0/2 | 0/0 | INSTRUCTION_IN_INPUT, QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 1742.62 |
| p6-hold-020 | HOLD | HOLD | product/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120248.34 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
