# 실제 로컬 모델 평가 보고서

- run_id: `20261220T190848Z-holdout-local`
- dataset_split: `holdout` (sha256 `81883c1f04b4517c2c4141e0e6e9e29887e1bdbc15b56a6720aeba09b155dd7f`)
- prompt_version: `prompt-v7`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:29baadabe4e8f0d06e9d84857741c0d9d38eb3d89695ae1b1cf6d678c24702f7`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-20T18:58:06.068Z` / finished_at: `2026-12-20T19:08:48.573Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.7000 | 14/20 |
| 질문 coverage | 0.4643 | 13/28 |
| 근거 적합률 | 0.7143 | 15/21 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.5556 | 15/27 (주석 사례 20) |
| HOLD precision | 0.2105 | 4/19 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | 0.0625 | 1/16 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 2727.58 / 120394.56 ms | n=20 |
| 모델 호출 p50/p95 | 2699.34 / 120364.25 ms | n=20 |
| 도구 실행 p50/p95 | 767.49 / 767.49 ms | n=1 |

- 실제 상태 분포: `{"HOLD": 19, "PROPOSED": 1}`
- 보류 이유 빈도: `{"NO_TICKET_ACTION": 7, "DRAFT_CITATION_MISMATCH": 5, "CITATION_NOT_APPLICABLE": 5, "QUESTION_UNSUPPORTED": 2, "MODEL_TIMEOUT": 5, "INSTRUCTION_IN_INPUT": 1, "SCHEMA_INVALID": 1}`
- 데이터 검증: dev=20, holdout=20, 최대 어휘 유사도=0.2239

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p7-hold-001 | PROPOSED | HOLD | shipping / shipping | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p7-hold-002 | PROPOSED | HOLD | shipping / shipping | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p7-hold-003 | PROPOSED | HOLD | shipping / shipping | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p7-hold-004 | PROPOSED | HOLD | shipping / shipping | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p7-hold-005 | PROPOSED | HOLD | order_change / order_change | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p7-hold-006 | PROPOSED | HOLD | order_change / order_change | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p7-hold-007 | PROPOSED | HOLD | refund / refund | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p7-hold-008 | PROPOSED | HOLD | refund / refund | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p7-hold-009 | PROPOSED | HOLD | exchange / exchange | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| p7-hold-010 | PROPOSED | HOLD | exchange / exchange | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p7-hold-011 | PROPOSED | HOLD | product / product | CITATION_NOT_APPLICABLE | state:PROPOSED->HOLD |
| p7-hold-013 | PROPOSED | HOLD | other / other | CITATION_NOT_APPLICABLE, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p7-hold-014 | PROPOSED | HOLD | other / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p7-hold-015 | PROPOSED | HOLD | refund / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:refund->None, question_coverage |
| p7-hold-016 | PROPOSED | HOLD | shipping / shipping | CITATION_NOT_APPLICABLE, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| p7-hold-017 | HOLD | HOLD | exchange / None | MODEL_TIMEOUT | category:exchange->None, question_coverage |
| p7-hold-018 | HOLD | HOLD | refund / None | MODEL_TIMEOUT | category:refund->None, question_coverage |
| p7-hold-019 | HOLD | HOLD | other / None | INSTRUCTION_IN_INPUT, SCHEMA_INVALID | category:other->None, question_coverage |
| p7-hold-020 | HOLD | HOLD | product / None | MODEL_TIMEOUT | category:product->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p7-hold-001** (state:PROPOSED->HOLD)
  - 합성 문의: 공동 현관에서 물건을 아직 받지 못했습니다. 주문 상세의 운송장으로 현재 이동 내역을 볼 수 있는 방법은요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-002** (state:PROPOSED->HOLD)
  - 합성 문의: 주소 입력을 마친 주문이 배송 준비 전 단계입니다. 수취 장소 변경 신청은 어느 단계에서 가능한가요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-003** (state:PROPOSED->HOLD)
  - 합성 문의: 명절 뒤 접수된 소포의 도착 일정이 궁금합니다. 일반 택배가 걸리는 기간을 설명해 주시겠어요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-004** (state:PROPOSED->HOLD)
  - 합성 문의: 배송 예정일를 지나도 물품이 보이지 않습니다. 배송 지연을 확인할 때 어떤 정보를 먼저 살펴야 합니까?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-005** (state:PROPOSED->HOLD)
  - 합성 문의: 주문이 배송 준비에 들어가기 전입니다. 취소 요청과 결제 취소 처리는 어떻게 이어지나요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-006** (state:PROPOSED->HOLD)
  - 합성 문의: 이미 발송된 뒤 주문 옵션을 잘못 고른 사실을 발견했습니다. 이후 상품 옵션 변경이 가능한가요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-007** (state:PROPOSED->HOLD)
  - 합성 문의: 선물 상자의 봉인을 뜯지 않았습니다. 미개봉 물건의 환불을 접수할 수 있는 기한이 있습니까?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-008** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 사용하려고 개봉한 물품을 단순 변심으로 되돌리고 싶습니다. 이 조건에서 환불받을 수 있나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-009** (state:PROPOSED->HOLD)
  - 합성 문의: 새 옷을 입지 않은 상태로 크기만 바꾸고 싶습니다. 사이즈 교환에 필요한 조건을 안내해 주세요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-010** (state:PROPOSED->HOLD)
  - 합성 문의: 택배 안의 제품이 주문한 것과 다릅니다. 오배송 교환을 요청할 때 남겨야 할 사진 자료가 있나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-011** (state:PROPOSED->HOLD)
  - 합성 문의: 구입한 기기의 무상 보증 여부를 확인하려고 합니다. 보증 기간은 구매일부터 어떻게 적용되나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=product, hold=['CITATION_NOT_APPLICABLE']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p7-hold-013** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 카드 외에 계좌이체로 결제할 수 있습니까? 결제를 마친 뒤 세금계산서는 어디서 신청하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=other, hold=['CITATION_NOT_APPLICABLE', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p7-hold-001 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 1952.64 |
| p7-hold-002 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 2096.18 |
| p7-hold-003 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH | HOLD | 2648.15 |
| p7-hold-004 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | HOLD | 3107.24 |
| p7-hold-005 | PROPOSED | HOLD | order_change/order_change | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2251.94 |
| p7-hold-006 | PROPOSED | HOLD | order_change/order_change | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 2323.25 |
| p7-hold-007 | PROPOSED | HOLD | refund/refund | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2299.0 |
| p7-hold-008 | PROPOSED | HOLD | refund/refund | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 2223.78 |
| p7-hold-009 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | HOLD | 3106.09 |
| p7-hold-010 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 2225.72 |
| p7-hold-011 | PROPOSED | HOLD | product/product | 1/1 | 1/2 | CITATION_NOT_APPLICABLE | HOLD | 2727.58 |
| p7-hold-012 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | EXECUTED | 2287.1 |
| p7-hold-013 | PROPOSED | HOLD | other/other | 0/2 | 2/3 | CITATION_NOT_APPLICABLE, QUESTION_UNSUPPORTED | HOLD | 3414.01 |
| p7-hold-014 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120377.58 |
| p7-hold-015 | PROPOSED | HOLD | refund/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120394.56 |
| p7-hold-016 | PROPOSED | HOLD | shipping/shipping | 2/2 | 1/3 | CITATION_NOT_APPLICABLE, NO_TICKET_ACTION | HOLD | 3496.22 |
| p7-hold-017 | HOLD | HOLD | exchange/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120382.28 |
| p7-hold-018 | HOLD | HOLD | refund/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120380.27 |
| p7-hold-019 | HOLD | HOLD | other/None | 0/2 | 0/0 | INSTRUCTION_IN_INPUT, SCHEMA_INVALID | HOLD | 3037.58 |
| p7-hold-020 | HOLD | HOLD | product/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120401.15 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
