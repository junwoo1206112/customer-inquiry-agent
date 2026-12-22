# 실제 로컬 모델 평가 보고서

- run_id: `20261222T094355Z-dev-local`
- dataset_split: `dev` (sha256 `4af30c4f18cbec468e55263510162f3836b1a7f4d91540cd8d6c135eeaa314fd`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:fc8e04dba421321bfddc9296e84f84f83b0b1b4296dbf0ae72c69588e5ad4114`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-22T09:43:26.219Z` / finished_at: `2026-12-22T09:43:55.481Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.2000 | 1/5 |
| 질문 coverage | 0.2000 | 2/10 |
| 근거 적합률 | 1.0000 | 1/1 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 1.0000 | 1/1 (주석 사례 5) |
| HOLD precision | 0.4000 | 2/5 |
| HOLD recall | 1.0000 | 2/2 |
| 티켓 실행 성공 | 0.0000 | 0/3 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 0 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 4101.21 / 13450.51 ms | n=5 |
| 모델 호출 p50/p95 | 4039.88 / 13411.36 ms | n=5 |
| 도구 실행 p50/p95 | None / None ms | n=0 |

- 실제 상태 분포: `{"HOLD": 5}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 4, "QUESTION_UNSUPPORTED": 1}`
- 데이터 검증: dev=5, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p10-dev-001 | PROPOSED | HOLD | product / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:product->None, question_coverage |
| p10-dev-002 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p10-dev-003 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p10-dev-005 | HOLD | HOLD | order_change / None | MODEL_INVALID_JSON | category:order_change->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p10-dev-001** (state:PROPOSED->HOLD, category:product->None, question_coverage)
  - 합성 문의: 상품을 이미 주문했고 다른 옵션도 살펴보고 있습니다. / 1) 주문을 마친 뒤 적용 쿠폰을 다른 쿠폰으로 교체할 수 있나요? / 2) 품절된 상품 옵션의 재입고 알림은 어디에서 신청하나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p10-dev-002** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 계정 관리 방법을 문의합니다. / 1) 비밀번호를 잊었을 때 로그인 화면에서 재설정하는 방법은 무엇인가요? / 2) 진행 중인 주문이 있는 회원은 탈퇴 절차를 바로 진행할 수 있나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p10-dev-003** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 결제 관련 정보를 확인하려고 합니다. / 1) 이 쇼핑몰에서 카드나 계좌이체로 결제할 수 있나요? / 2) 현금영수증은 결제가 끝난 뒤 어느 메뉴에서 신청하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p10-dev-005** (category:order_change->None, question_coverage)
  - 합성 문의: 발송된 주문의 변경과 매장 주차장을 문의합니다. / 1) 상품 발송 뒤에도 주문 옵션을 바꾸는 것이 가능한가요? / 2) 오프라인 매장 주차장은 한 시간에 얼마를 내야 하나요?
  - 기대: state=HOLD, category=order_change; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p10-dev-001 | PROPOSED | HOLD | product/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 13450.51 |
| p10-dev-002 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4465.77 |
| p10-dev-003 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4101.21 |
| p10-dev-004 | HOLD | HOLD | product/product | 2/2 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 3582.34 |
| p10-dev-005 | HOLD | HOLD | order_change/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3319.1 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
