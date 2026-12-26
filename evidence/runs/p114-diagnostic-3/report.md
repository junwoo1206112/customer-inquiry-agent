# 실제 로컬 모델 평가 보고서

- run_id: `20261226T183957Z-dev-local`
- dataset_split: `dev` (sha256 `2fe089544ef22b3cd085061dba228e2bf59daab5cad9b84502b5eba9c3309312`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1+unsupported-category-hold-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:8473fbfa814b00c529516adf002da6ebeac01ed84bacb490238637d60c6e394e`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-26T18:39:20.734Z` / finished_at: `2026-12-26T18:39:57.001Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.4000 | 4/10 |
| 질문 coverage | 0.4000 | 8/20 |
| 근거 적합률 | 0.8333 | 5/6 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.8333 | 5/6 (주석 사례 10) |
| HOLD precision | 0.5556 | 5/9 |
| HOLD recall | 1.0000 | 5/5 |
| 티켓 실행 성공 | 0.2000 | 1/5 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 3565.51 / 3986.47 ms | n=10 |
| 모델 호출 p50/p95 | 3537.91 / 3943.87 ms | n=10 |
| 도구 실행 p50/p95 | 798.69 / 798.69 ms | n=1 |

- 실제 상태 분포: `{"HOLD": 9, "PROPOSED": 1}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 6, "QUESTION_UNSUPPORTED": 3, "DRAFT_CITATION_MISMATCH": 1}`
- 데이터 검증: dev=10, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p114-dev-001 | PROPOSED | HOLD | product / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:product->None, question_coverage |
| p114-dev-002 | PROPOSED | HOLD | refund / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:refund->None, question_coverage |
| p114-dev-004 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p114-dev-006 | HOLD | HOLD | refund / None | MODEL_INVALID_JSON | category:refund->None, question_coverage |
| p114-dev-007 | PROPOSED | HOLD | order_change / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:order_change->None, question_coverage |
| p114-dev-009 | HOLD | HOLD | other / None | MODEL_INVALID_JSON | category:other->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p114-dev-001** (state:PROPOSED->HOLD, category:product->None, question_coverage)
  - 합성 문의: 쿠폰 적용과 상품 화면을 확인합니다. / 1) 주문이 완료된 다음 다른 할인 쿠폰으로 바꿀 수 있나요? / 2) 상품 상세 페이지의 현재 재고 상태는 어디에서 확인하나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p114-dev-002** (state:PROPOSED->HOLD, category:refund->None, question_coverage)
  - 합성 문의: 환불 가능 조건과 처리 기간을 확인합니다. / 1) 포장을 개봉한 상품을 단순 변심으로 환불받을 수 있나요? / 2) 회수와 검수를 마친 뒤 환불금 처리에는 영업일 기준 며칠이 걸리나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p114-dev-004** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 결제와 상담 기간 두 가지를 확인합니다. / 1) 가상계좌 입금 확인에 최대 몇 영업일이 필요한가요? / 2) 접수된 상담 티켓은 담당자가 영업일 기준 언제 확인하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p114-dev-006** (category:refund->None, question_coverage)
  - 합성 문의: 미개봉 환불과 송금 정보를 확인합니다. / 1) 미개봉 상품의 환불 신청 마감은 배송 완료일부터 며칠 뒤인가요? / 2) 환불금 송금에 사용하는 은행 이름은 무엇인가요?
  - 기대: state=HOLD, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p114-dev-007** (state:PROPOSED->HOLD, category:order_change->None, question_coverage)
  - 합성 문의: 주문 변경 정책을 두 시점에서 확인합니다. / 1) 배송 준비 전에는 주문 상세에서 취소를 요청할 수 있나요? / 2) 발송된 뒤에는 주문 옵션을 수정할 수 있나요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p114-dev-009** (category:other->None, question_coverage)
  - 합성 문의: 상담 기록과 배송 조회 주기를 확인합니다. / 1) 상담 티켓은 어떤 목적으로 기록되나요? / 2) 배송 조회 정보는 몇 분 간격으로 자동 갱신되나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p114-dev-001 | PROPOSED | HOLD | product/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3565.51 |
| p114-dev-002 | PROPOSED | HOLD | refund/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3767.17 |
| p114-dev-003 | PROPOSED | PROPOSED | product/product | 2/2 | 2/2 | - | EXECUTED | 3859.62 |
| p114-dev-004 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3848.72 |
| p114-dev-005 | HOLD | HOLD | product/product | 2/2 | 1/2 | QUESTION_UNSUPPORTED | HOLD | 3588.61 |
| p114-dev-006 | HOLD | HOLD | refund/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3031.49 |
| p114-dev-007 | PROPOSED | HOLD | order_change/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3986.47 |
| p114-dev-008 | HOLD | HOLD | other/other | 2/2 | 1/1 | DRAFT_CITATION_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 3293.15 |
| p114-dev-009 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 2795.56 |
| p114-dev-010 | HOLD | HOLD | refund/refund | 2/2 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 3335.13 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
