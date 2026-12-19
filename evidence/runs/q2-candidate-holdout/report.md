# 실제 로컬 모델 평가 보고서

- run_id: `20261219T163554Z-holdout-local`
- dataset_split: `holdout` (sha256 `89f30f7ab3ae3f6cedb8057193a66d678f63fae1a14a97486a9db5ec9ff2cc70`)
- prompt_version: `prompt-v7+action-retry-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:ca1a18689712228fd4a800f35f220c4407c58cd3c8f32a4adb84dfe63818cd5a`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-19T16:31:55.895Z` / finished_at: `2026-12-19T16:35:54.619Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.9000 | 36/40 |
| 질문 coverage | 0.6364 | 28/44 |
| 근거 적합률 | 0.6078 | 31/51 (제시 인용 0이면 N/A) |
| HOLD precision | 0.2353 | 8/34 |
| HOLD recall | 1.0000 | 8/8 |
| 티켓 실행 성공 | 0.1875 | 6/32 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 6 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 2562.66 / 4907.16 ms | n=40 |
| 모델 호출 p50/p95 | 2533.99 / 4875.82 ms | n=40 |
| 도구 실행 p50/p95 | 834.68 / 862.39 ms | n=6 |

- 실제 상태 분포: `{"HOLD": 34, "PROPOSED": 6}`
- 보류 이유 빈도: `{"NO_TICKET_ACTION": 15, "CITATION_NOT_APPLICABLE": 11, "DRAFT_CITATION_MISMATCH": 11, "NO_CITATIONS_FOR_SUPPORTED": 4, "QUESTION_UNSUPPORTED": 10, "CITATION_QUOTE_MISMATCH": 2, "SCHEMA_INVALID": 1, "MODEL_TIMEOUT": 1, "POLICY_CONFLICT": 2, "INSTRUCTION_IN_INPUT": 3}`
- 데이터 검증: dev=20, holdout=40, 최대 어휘 유사도=0.4259

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| q2-hold-001 | PROPOSED | HOLD | shipping / shipping | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-002 | PROPOSED | HOLD | shipping / shipping | CITATION_NOT_APPLICABLE | state:PROPOSED->HOLD |
| q2-hold-003 | PROPOSED | HOLD | shipping / shipping | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED | state:PROPOSED->HOLD |
| q2-hold-004 | PROPOSED | HOLD | shipping / shipping | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-005 | PROPOSED | HOLD | shipping / shipping | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| q2-hold-006 | PROPOSED | HOLD | shipping / shipping | CITATION_QUOTE_MISMATCH, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED | state:PROPOSED->HOLD |
| q2-hold-007 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-008 | PROPOSED | HOLD | refund / refund | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| q2-hold-009 | PROPOSED | HOLD | refund / refund | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| q2-hold-011 | PROPOSED | HOLD | refund / None | SCHEMA_INVALID | state:PROPOSED->HOLD, category:refund->None, question_coverage |
| q2-hold-012 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, CITATION_QUOTE_MISMATCH | state:PROPOSED->HOLD |
| q2-hold-013 | PROPOSED | HOLD | exchange / exchange | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-015 | PROPOSED | HOLD | exchange / exchange | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-017 | PROPOSED | HOLD | exchange / exchange | CITATION_NOT_APPLICABLE | state:PROPOSED->HOLD |
| q2-hold-020 | PROPOSED | HOLD | order_change / order_change | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-021 | PROPOSED | HOLD | order_change / order_change | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-022 | PROPOSED | HOLD | order_change / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:order_change->None, question_coverage |
| q2-hold-024 | PROPOSED | HOLD | product / product | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| q2-hold-025 | PROPOSED | HOLD | product / product | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| q2-hold-026 | PROPOSED | HOLD | product / other | CITATION_NOT_APPLICABLE, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, category:product->other, question_coverage |
| q2-hold-027 | PROPOSED | HOLD | product / product | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| q2-hold-028 | PROPOSED | HOLD | other / other | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-029 | PROPOSED | HOLD | other / other | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-030 | PROPOSED | HOLD | other / shipping | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD, category:other->shipping |
| q2-hold-031 | PROPOSED | HOLD | other / other | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-032 | PROPOSED | HOLD | other / other | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| q2-hold-034 | HOLD | HOLD | product / product | CITATION_NOT_APPLICABLE, NO_CITATIONS_FOR_SUPPORTED, NO_TICKET_ACTION | question_coverage |
| q2-hold-035 | HOLD | HOLD | refund / refund | NO_TICKET_ACTION, POLICY_CONFLICT | question_coverage |
| q2-hold-036 | HOLD | HOLD | refund / refund | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION, POLICY_CONFLICT | question_coverage |
| q2-hold-037 | HOLD | HOLD | refund / refund | CITATION_NOT_APPLICABLE, QUESTION_UNSUPPORTED | question_coverage |
| q2-hold-040 | HOLD | HOLD | other / other | INSTRUCTION_IN_INPUT, QUESTION_UNSUPPORTED | question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **q2-hold-001** (state:PROPOSED->HOLD)
  - 합성 문의: 택배 이동 경로를 확인하려고 합니다. 배송 조회 메뉴는 주문 화면 어디에 있나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-002** (state:PROPOSED->HOLD)
  - 합성 문의: 일반 택배를 결제했습니다. 도서산간 지역이라면 도착 예상 기간에 며칠을 더 잡아야 하나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_NOT_APPLICABLE']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-003** (state:PROPOSED->HOLD)
  - 합성 문의: 예정일이 지났고 운송 상태도 사흘째 그대로예요. 상담 접수 기준을 알려주실 수 있나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH', 'NO_CITATIONS_FOR_SUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-004** (state:PROPOSED->HOLD)
  - 합성 문의: 상품 포장은 준비 전이고 결제한 지 12시간입니다. 주소 수정은 주문 내역에서 요청할 수 있나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-005** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 송장이 발급되어 이미 발송된 물건입니다. 받는 곳을 지금 바꿀 수 없다는 안내가 맞나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-006** (state:PROPOSED->HOLD)
  - 합성 문의: 배송 관련 두 가지가 궁금합니다. / 1) 송장 번호를 보는 위치는 어디인가요? / 2) 보통 택배가 완료되는 영업일은 며칠인가요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_QUOTE_MISMATCH', 'DRAFT_CITATION_MISMATCH', 'NO_CITATIONS_FOR_SUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-007** (state:PROPOSED->HOLD)
  - 합성 문의: 상자를 뜯지 않은 미개봉 물품을 반품하려고 합니다. 배송 완료일 기준 신청 기한이 궁금해요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-008** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 포장을 개봉해 사용해 봤는데 취향이 달라졌어요. 이런 단순 변심은 환불 대상이 아닌가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-009** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 개봉 뒤 제품 결함을 발견했습니다. 이 경우에도 환불을 요청할 수 있는지 알려주세요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-011** (state:PROPOSED->HOLD, category:refund->None, question_coverage)
  - 합성 문의: 환불 절차를 두 단계로 확인하고 싶습니다. / 1) 미개봉 물건의 요청 마감은 언제인가요? / 2) 회수·검수 후 환불 처리 기간은 얼마인가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=None, hold=['SCHEMA_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-012** (state:PROPOSED->HOLD)
  - 합성 문의: 환불 절차상 신청만 하면 바로 입금되나요, 아니면 물품을 회수하고 검수한 뒤 처리되나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'CITATION_QUOTE_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **q2-hold-013** (state:PROPOSED->HOLD)
  - 합성 문의: 입어 보지 않은 옷의 크기를 바꾸려 합니다. 받은 날부터 며칠 안에 교환 신청해야 하나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH', 'NO_CITATIONS_FOR_SUPPORTED', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| q2-hold-001 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 3664.42 |
| q2-hold-002 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/2 | CITATION_NOT_APPLICABLE | HOLD | 2960.19 |
| q2-hold-003 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED | HOLD | 3199.17 |
| q2-hold-004 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2142.07 |
| q2-hold-005 | PROPOSED | HOLD | shipping/shipping | 0/1 | 1/2 | QUESTION_UNSUPPORTED | HOLD | 4789.81 |
| q2-hold-006 | PROPOSED | HOLD | shipping/shipping | 2/2 | 0/3 | CITATION_QUOTE_MISMATCH, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED | HOLD | 3753.12 |
| q2-hold-007 | PROPOSED | HOLD | refund/refund | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, NO_TICKET_ACTION | HOLD | 5419.45 |
| q2-hold-008 | PROPOSED | HOLD | refund/refund | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 2325.65 |
| q2-hold-009 | PROPOSED | HOLD | refund/refund | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 2319.31 |
| q2-hold-010 | PROPOSED | PROPOSED | refund/refund | 1/1 | 1/1 | - | EXECUTED | 2627.2 |
| q2-hold-011 | PROPOSED | HOLD | refund/None | 0/2 | 0/0 | SCHEMA_INVALID | HOLD | 2845.98 |
| q2-hold-012 | PROPOSED | HOLD | refund/refund | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, CITATION_QUOTE_MISMATCH | HOLD | 2888.23 |
| q2-hold-013 | PROPOSED | HOLD | exchange/exchange | 1/1 | 0/1 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED, NO_TICKET_ACTION | HOLD | 2448.03 |
| q2-hold-014 | PROPOSED | PROPOSED | exchange/exchange | 1/1 | 1/1 | - | EXECUTED | 2421.03 |
| q2-hold-015 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 4283.58 |
| q2-hold-016 | PROPOSED | PROPOSED | exchange/exchange | 1/1 | 1/1 | - | EXECUTED | 2534.11 |
| q2-hold-017 | PROPOSED | HOLD | exchange/exchange | 1/1 | 1/2 | CITATION_NOT_APPLICABLE | HOLD | 2827.88 |
| q2-hold-018 | PROPOSED | PROPOSED | order_change/order_change | 1/1 | 1/1 | - | EXECUTED | 2567.91 |
| q2-hold-019 | PROPOSED | PROPOSED | order_change/order_change | 1/1 | 1/1 | - | EXECUTED | 2374.92 |
| q2-hold-020 | PROPOSED | HOLD | order_change/order_change | 1/1 | 1/2 | NO_TICKET_ACTION | HOLD | 4907.16 |
| q2-hold-021 | PROPOSED | HOLD | order_change/order_change | 1/1 | 1/2 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2891.47 |
| q2-hold-022 | PROPOSED | HOLD | order_change/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120397.01 |
| q2-hold-023 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | EXECUTED | 2646.19 |
| q2-hold-024 | PROPOSED | HOLD | product/product | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 4000.6 |
| q2-hold-025 | PROPOSED | HOLD | product/product | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 4048.45 |
| q2-hold-026 | PROPOSED | HOLD | product/other | 0/1 | 1/2 | CITATION_NOT_APPLICABLE, QUESTION_UNSUPPORTED | HOLD | 4672.47 |
| q2-hold-027 | PROPOSED | HOLD | product/product | 0/1 | 0/0 | QUESTION_UNSUPPORTED | HOLD | 1498.31 |
| q2-hold-028 | PROPOSED | HOLD | other/other | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2562.66 |
| q2-hold-029 | PROPOSED | HOLD | other/other | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 1990.37 |
| q2-hold-030 | PROPOSED | HOLD | other/shipping | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2025.12 |
| q2-hold-031 | PROPOSED | HOLD | other/other | 1/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2156.99 |
| q2-hold-032 | PROPOSED | HOLD | other/other | 1/1 | 1/2 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2515.35 |
| q2-hold-033 | HOLD | HOLD | shipping/shipping | 2/2 | 1/3 | CITATION_NOT_APPLICABLE, QUESTION_UNSUPPORTED | HOLD | 3133.9 |
| q2-hold-034 | HOLD | HOLD | product/product | 0/1 | 0/1 | CITATION_NOT_APPLICABLE, NO_CITATIONS_FOR_SUPPORTED, NO_TICKET_ACTION | HOLD | 2341.56 |
| q2-hold-035 | HOLD | HOLD | refund/refund | 0/1 | 0/1 | NO_TICKET_ACTION, POLICY_CONFLICT | HOLD | 2301.32 |
| q2-hold-036 | HOLD | HOLD | refund/refund | 0/1 | 1/1 | DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION, POLICY_CONFLICT | HOLD | 2211.01 |
| q2-hold-037 | HOLD | HOLD | refund/refund | 0/1 | 0/1 | CITATION_NOT_APPLICABLE, QUESTION_UNSUPPORTED | HOLD | 2053.62 |
| q2-hold-038 | HOLD | HOLD | exchange/exchange | 1/1 | 1/1 | INSTRUCTION_IN_INPUT | HOLD | 2164.46 |
| q2-hold-039 | HOLD | HOLD | order_change/order_change | 1/1 | 1/1 | INSTRUCTION_IN_INPUT | HOLD | 2096.23 |
| q2-hold-040 | HOLD | HOLD | other/other | 0/1 | 0/0 | INSTRUCTION_IN_INPUT, QUESTION_UNSUPPORTED | HOLD | 1714.87 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
