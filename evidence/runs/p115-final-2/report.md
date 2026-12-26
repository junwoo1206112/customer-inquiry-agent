# 실제 로컬 모델 평가 보고서

- run_id: `20261226T213248Z-dev-local`
- dataset_split: `dev` (sha256 `a9c158024a0b149efda89c41f5e320e43f4ed422f63db535c6a262aa37500db1`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1+unsupported-category-hold-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:36d22c14108a59ff47cdf55b6c3d5379b0ecac1072c41c4404ee7f5abd159839`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-26T21:32:26.180Z` / finished_at: `2026-12-26T21:32:48.377Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.5000 | 3/6 |
| 질문 coverage | 0.4167 | 5/12 |
| 근거 적합률 | 1.0000 | 5/5 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 1.0000 | 5/5 (주석 사례 6) |
| HOLD precision | 0.4000 | 2/5 |
| HOLD recall | 1.0000 | 2/2 |
| 티켓 실행 성공 | 0.2500 | 1/4 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 3119.27 / 4423.45 ms | n=6 |
| 모델 호출 p50/p95 | 3098.6 / 4396.95 ms | n=6 |
| 도구 실행 p50/p95 | 403.96 / 403.96 ms | n=1 |

- 실제 상태 분포: `{"PROPOSED": 1, "HOLD": 5}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 3, "QUESTION_UNSUPPORTED": 2, "DRAFT_CITATION_MISMATCH": 1}`
- 데이터 검증: dev=6, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p115-dev-002 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p115-dev-003 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p115-dev-004 | PROPOSED | HOLD | order_change / order_change | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p115-dev-006 | HOLD | HOLD | order_change / None | MODEL_INVALID_JSON | category:order_change->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p115-dev-002** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 계정 사용 절차 두 가지가 궁금합니다. / 1) 비밀번호를 잃어버렸다면 로그인 화면의 어느 메뉴에서 다시 설정하나요? / 2) 진행 중인 주문이 있는데 마이페이지의 회원 정보에서 바로 탈퇴할 수 있나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p115-dev-003** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 결제 확인과 상담 처리 안내를 묻습니다. / 1) 가상계좌에 돈을 넣은 뒤 입금 확인까지 최대 어느 정도 걸리나요? / 2) 접수한 상담 티켓을 담당자가 확인하는 데 영업일로 며칠이 필요한가요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p115-dev-004** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 주문 취소와 발송 뒤 옵션 처리를 묻습니다. / 1) 결제는 끝났지만 배송 준비가 시작되지 않았다면 주문 상세에서 취소할 수 있나요? / 2) 상품을 이미 발송했다면 주문 옵션 변경을 계속 요청할 수 있나요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p115-dev-006** (category:order_change->None, question_coverage)
  - 합성 문의: 발송 뒤 변경과 창고 작업을 확인합니다. / 1) 상품 발송 이후에 주문 옵션을 수정할 수 있나요? / 2) 창고 작업자가 매일 주문을 마감하는 시각은 몇 시인가요?
  - 기대: state=HOLD, category=order_change; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p115-dev-001 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 4199.97 |
| p115-dev-002 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3669.49 |
| p115-dev-003 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3091.65 |
| p115-dev-004 | PROPOSED | HOLD | order_change/order_change | 1/2 | 2/2 | QUESTION_UNSUPPORTED | HOLD | 4423.45 |
| p115-dev-005 | HOLD | HOLD | other/other | 2/2 | 1/1 | DRAFT_CITATION_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 3119.27 |
| p115-dev-006 | HOLD | HOLD | order_change/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3059.46 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
