# 실제 로컬 모델 평가 보고서

- run_id: `20261222T200635Z-dev-local`
- dataset_split: `dev` (sha256 `b68d392322e37ccbb569171ad76f06ca940e6eb4e43728832a0d62d49a25cd27`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:99e5b8a456de6bafdd163cbd5e53e7a282eadf24b27f0d86885d8ffa8f8c74a7`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-22T20:06:05.346Z` / finished_at: `2026-12-22T20:06:35.703Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.3333 | 2/6 |
| 질문 coverage | 0.3333 | 4/12 |
| 근거 적합률 | 0.6667 | 2/3 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.6667 | 2/3 (주석 사례 6) |
| HOLD precision | 0.8333 | 5/6 |
| HOLD recall | 1.0000 | 5/5 |
| 티켓 실행 성공 | 0.0000 | 0/1 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 0 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 4740.75 / 5590.52 ms | n=6 |
| 모델 호출 p50/p95 | 4705.31 / 5560.23 ms | n=6 |
| 도구 실행 p50/p95 | None / None ms | n=0 |

- 실제 상태 분포: `{"HOLD": 6}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 4, "QUESTION_UNSUPPORTED": 2}`
- 데이터 검증: dev=6, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p113-dev-001 | HOLD | HOLD | exchange / None | MODEL_INVALID_JSON | category:exchange->None, question_coverage |
| p113-dev-002 | HOLD | HOLD | other / None | MODEL_INVALID_JSON | category:other->None, question_coverage |
| p113-dev-003 | HOLD | HOLD | shipping / None | MODEL_INVALID_JSON | category:shipping->None, question_coverage |
| p113-dev-006 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p113-dev-001** (category:exchange->None, question_coverage)
  - 합성 문의: 불량 교환과 재고 화면 표시를 확인합니다. / 1) 불량 상품은 수령일부터 며칠 이내 무상 교환을 요청할 수 있나요? / 2) 상품 재고 화면의 글자 크기는 몇 단계로 조절할 수 있나요?
  - 기대: state=HOLD, category=exchange; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p113-dev-002** (category:other->None, question_coverage)
  - 합성 문의: 계정 재설정과 배송 화면 표시를 묻습니다. / 1) 비밀번호를 잊었을 때 어떤 메뉴에서 재설정하나요? / 2) 배송 조회 아이콘은 어떤 모양인가요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p113-dev-003** (category:shipping->None, question_coverage)
  - 합성 문의: 지연 대응과 재고 화면 표시를 묻습니다. / 1) 배송이 지연되어 3영업일 동안 상태 변화가 없을 때 어디에 문의하나요? / 2) 재고 화면 글자 크기는 몇 단계인가요?
  - 기대: state=HOLD, category=shipping; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p113-dev-006** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 결제 안내의 두 항목을 확인합니다. / 1) 계좌이체로 결제할 수 있나요? / 2) 현금영수증은 어디에서 신청하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p113-dev-001 | HOLD | HOLD | exchange/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4813.09 |
| p113-dev-002 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 5590.52 |
| p113-dev-003 | HOLD | HOLD | shipping/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4665.32 |
| p113-dev-004 | HOLD | HOLD | exchange/exchange | 2/2 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 4735.37 |
| p113-dev-005 | HOLD | HOLD | shipping/shipping | 2/2 | 1/2 | QUESTION_UNSUPPORTED | HOLD | 5521.54 |
| p113-dev-006 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4740.75 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
