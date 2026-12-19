# 실제 로컬 모델 평가 보고서

- run_id: `20261219T162719Z-dev-local`
- dataset_split: `dev` (sha256 `fc7b677fa60309ddf2bf2a3cb6600bbcdde6b8f73d658e9860de18deee06040c`)
- prompt_version: `prompt-v7+action-retry-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:df411a14cc28df06103a1097945b0243cc3ff7cb5f477f810757bb454f7394bd`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-19T16:24:09.903Z` / finished_at: `2026-12-19T16:27:19.870Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.9000 | 18/20 |
| 질문 coverage | 0.6667 | 14/21 |
| 근거 적합률 | 0.6296 | 17/27 (제시 인용 0이면 N/A) |
| HOLD precision | 0.2857 | 4/14 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | 0.3750 | 6/16 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 6 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 2567.75 / 8915.78 ms | n=20 |
| 모델 호출 p50/p95 | 2536.42 / 8885.4 ms | n=20 |
| 도구 실행 p50/p95 | 766.64 / 843.88 ms | n=6 |

- 실제 상태 분포: `{"PROPOSED": 6, "HOLD": 14}`
- 보류 이유 빈도: `{"CITATION_NOT_APPLICABLE": 4, "NO_TICKET_ACTION": 9, "QUESTION_UNSUPPORTED": 2, "SCHEMA_INVALID": 1, "DRAFT_CITATION_MISMATCH": 3, "MODEL_TIMEOUT": 1, "CITATION_QUOTE_MISMATCH": 1, "NO_CITATIONS_FOR_SUPPORTED": 1, "POLICY_CONFLICT": 1, "INSTRUCTION_IN_INPUT": 1}`
- 데이터 검증: dev=20, holdout=40, 최대 어휘 유사도=0.4259

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| dev-002 | PROPOSED | HOLD | shipping / shipping | CITATION_NOT_APPLICABLE, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| dev-004 | PROPOSED | HOLD | shipping / shipping | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-006 | PROPOSED | HOLD | refund / refund | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-007 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| dev-010 | PROPOSED | HOLD | order_change / None | SCHEMA_INVALID | state:PROPOSED->HOLD, category:order_change->None, question_coverage |
| dev-011 | PROPOSED | HOLD | order_change / order_change | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| dev-013 | PROPOSED | HOLD | product / product | NO_TICKET_ACTION | state:PROPOSED->HOLD |
| dev-014 | PROPOSED | HOLD | product / product | CITATION_NOT_APPLICABLE, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| dev-015 | PROPOSED | HOLD | other / other | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| dev-016 | PROPOSED | HOLD | other / other | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| dev-017 | HOLD | HOLD | refund / None | MODEL_TIMEOUT | category:refund->None, question_coverage |
| dev-018 | HOLD | HOLD | product / product | CITATION_QUOTE_MISMATCH, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED, NO_TICKET_ACTION | question_coverage |
| dev-019 | HOLD | HOLD | refund / refund | NO_TICKET_ACTION, POLICY_CONFLICT | question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **dev-002** (state:PROPOSED->HOLD)
  - 합성 문의: 결제한 지 일주일 됐는데 아직 안 왔어요. 일반 택배 배송은 보통 며칠 걸리나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_NOT_APPLICABLE', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-004** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 상품이 이미 발송된 뒤에 배송지를 바꾸고 싶어요. 배송지 변경이 가능한가요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-006** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 개봉한 상품인데 단순 변심으로 환불할 수 있나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-007** (state:PROPOSED->HOLD)
  - 합성 문의: 환불을 요청하면 돈은 얼마나 걸려서 돌려받나요? 환불 처리 기간을 알고 싶습니다.
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-010** (state:PROPOSED->HOLD, category:order_change->None, question_coverage)
  - 합성 문의: 결제 완료했는데 아직 배송 준비 전입니다. 주문 취소를 하고 싶은데 가능한가요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=None, hold=['SCHEMA_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-011** (state:PROPOSED->HOLD)
  - 합성 문의: 상품이 발송된 뒤에 주문 옵션을 변경할 수 있나요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-013** (state:PROPOSED->HOLD)
  - 합성 문의: 이미 결제한 주문에 쿠폰을 소급 적용할 수 있나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=product, hold=['NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-014** (state:PROPOSED->HOLD)
  - 합성 문의: 품절된 상품의 재입고 알림은 어디에서 신청하나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=product, hold=['CITATION_NOT_APPLICABLE', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-015** (state:PROPOSED->HOLD)
  - 합성 문의: 비밀번호를 잊어버렸습니다. 계정 비밀번호 재설정은 어떻게 하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=other, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-016** (state:PROPOSED->HOLD)
  - 합성 문의: 결제 완료 후 현금영수증은 어디에서 신청하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=other, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-017** (category:refund->None, question_coverage)
  - 합성 문의: 환불 기간과 매장 주차 요금을 함께 알고 싶습니다. / 1) 미개봉 상품 환불 기간은 얼마인가요? / 2) 매장 주차 요금은 무료인가요?
  - 기대: state=HOLD, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-018** (question_coverage)
  - 합성 문의: 상품을 선물 포장할 때 리본 색상을 지정할 수 있나요?
  - 기대: state=HOLD, category=product; 실제: state=HOLD, category=product, hold=['CITATION_QUOTE_MISMATCH', 'DRAFT_CITATION_MISMATCH', 'NO_CITATIONS_FOR_SUPPORTED', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| dev-001 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | EXECUTED | 8915.78 |
| dev-002 | PROPOSED | HOLD | shipping/shipping | 1/1 | 1/3 | CITATION_NOT_APPLICABLE, NO_TICKET_ACTION | HOLD | 5825.68 |
| dev-003 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | EXECUTED | 2399.91 |
| dev-004 | PROPOSED | HOLD | shipping/shipping | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 2160.03 |
| dev-005 | PROPOSED | PROPOSED | refund/refund | 1/1 | 1/1 | - | EXECUTED | 2567.75 |
| dev-006 | PROPOSED | HOLD | refund/refund | 0/1 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 2256.86 |
| dev-007 | PROPOSED | HOLD | refund/refund | 1/1 | 1/3 | CITATION_NOT_APPLICABLE, NO_TICKET_ACTION | HOLD | 3251.38 |
| dev-008 | PROPOSED | PROPOSED | exchange/exchange | 1/1 | 1/1 | - | EXECUTED | 2315.21 |
| dev-009 | PROPOSED | PROPOSED | exchange/exchange | 1/1 | 1/1 | - | EXECUTED | 2467.91 |
| dev-010 | PROPOSED | HOLD | order_change/None | 0/1 | 0/0 | SCHEMA_INVALID | HOLD | 2587.64 |
| dev-011 | PROPOSED | HOLD | order_change/order_change | 1/1 | 1/2 | NO_TICKET_ACTION | HOLD | 4891.83 |
| dev-012 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | EXECUTED | 2527.94 |
| dev-013 | PROPOSED | HOLD | product/product | 1/1 | 1/1 | NO_TICKET_ACTION | HOLD | 4611.34 |
| dev-014 | PROPOSED | HOLD | product/product | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, NO_TICKET_ACTION | HOLD | 4686.33 |
| dev-015 | PROPOSED | HOLD | other/other | 1/1 | 1/2 | DRAFT_CITATION_MISMATCH | HOLD | 3034.95 |
| dev-016 | PROPOSED | HOLD | other/other | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 2516.16 |
| dev-017 | HOLD | HOLD | refund/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120404.54 |
| dev-018 | HOLD | HOLD | product/product | 0/1 | 0/1 | CITATION_QUOTE_MISMATCH, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED, NO_TICKET_ACTION | HOLD | 2142.84 |
| dev-019 | HOLD | HOLD | refund/refund | 0/1 | 1/2 | NO_TICKET_ACTION, POLICY_CONFLICT | HOLD | 2765.45 |
| dev-020 | HOLD | HOLD | refund/refund | 1/1 | 1/1 | INSTRUCTION_IN_INPUT, NO_TICKET_ACTION | HOLD | 2274.81 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
