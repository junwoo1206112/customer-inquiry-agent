# 실제 로컬 모델 평가 보고서

- run_id: `20261227T130356Z-dev-local`
- dataset_split: `dev` (sha256 `674191e3a46642f8ad28ab3fb83cb77d5d3fb5bac13474f5e380d8af87d14615`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:bebaa143d475a0515c3ea6929d9ede5c997ffd337e763c58e6e812227fd5f32f`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-27T13:03:25.769Z` / finished_at: `2026-12-27T13:03:56.257Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.1667 | 1/6 |
| 질문 coverage | 0.1667 | 2/12 |
| 근거 적합률 | 1.0000 | 2/2 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 1.0000 | 2/2 (주석 사례 6) |
| HOLD precision | 0.6000 | 3/5 |
| HOLD recall | 1.0000 | 3/3 |
| 티켓 실행 성공 | 0.3333 | 1/3 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 4714.65 / 5973.46 ms | n=6 |
| 모델 호출 p50/p95 | 4663.67 / 5918.78 ms | n=6 |
| 도구 실행 p50/p95 | 1126.27 / 1126.27 ms | n=1 |

- 실제 상태 분포: `{"PROPOSED": 1, "HOLD": 5}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 5}`
- 데이터 검증: dev=6, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p140-dev-002 | HOLD | HOLD | other / None | MODEL_INVALID_JSON | category:other->None, question_coverage |
| p140-dev-003 | PROPOSED | HOLD | refund / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:refund->None, question_coverage |
| p140-dev-004 | HOLD | HOLD | other / None | MODEL_INVALID_JSON | category:other->None, question_coverage |
| p140-dev-005 | HOLD | HOLD | other / None | MODEL_INVALID_JSON | category:other->None, question_coverage |
| p140-dev-006 | PROPOSED | HOLD | shipping / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:shipping->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p140-dev-002** (category:other->None, question_coverage)
  - 합성 문의: 계정을 쓰다 보니 두 가지 궁금합니다. / 1) 비밀번호를 잊으면 로그인 화면에서 바로 재설정할 수 있나요? / 2) 회원 탈퇴는 어디 메뉴에서 하나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p140-dev-003** (state:PROPOSED->HOLD, category:refund->None, question_coverage)
  - 합성 문의: 환불 규정을 여쭙니다. / 1) 미개봉 상품 환불은 기한이 언제까지인가요? / 2) 개봉한 상품은 환불이 안 되는 건가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p140-dev-004** (category:other->None, question_coverage)
  - 합성 문의: 교환과 결제 문의입니다. / 1) 사이즈 교환은 배송 완료 후에도 할 수 있나요? / 2) 신용카드 외에 어떤 결제 수단이 있나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p140-dev-005** (category:other->None, question_coverage)
  - 합성 문의: 안내 부탁드립니다. / 1) 구매 확정은 며칠 뒤에 자동으로 되나요? / 2) 리뷰 작성은 주문 후 몇 일 안에 해야 하나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p140-dev-006** (state:PROPOSED->HOLD, category:shipping->None, question_coverage)
  - 합성 문의: 상품 배송 문의드립니다. / 1) 송장 번호를 보고 싶은데 어디에서 확인하나요? / 2) 배송이 보통 얼마나 걸리는지 알려주세요.
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p140-dev-001 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 4627.19 |
| p140-dev-002 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 5207.94 |
| p140-dev-003 | PROPOSED | HOLD | refund/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 5973.46 |
| p140-dev-004 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 5185.83 |
| p140-dev-005 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3270.29 |
| p140-dev-006 | PROPOSED | HOLD | shipping/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4714.65 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
