# 실제 로컬 모델 평가 보고서

- run_id: `20261222T191846Z-dev-local`
- dataset_split: `dev` (sha256 `54e965d243e834c3ffff9f866496cfb8245dc339b4adc23929a8bf4beac0b68c`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1+per-question-action-retry-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:2d05bac03cc1fe5feb9e32397fdcf410929f746a8994ce334785807a1d9fcc62`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-22T19:18:02.622Z` / finished_at: `2026-12-22T19:18:46.194Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.6250 | 5/8 |
| 질문 coverage | 0.6250 | 10/16 |
| 근거 적합률 | 1.0000 | 7/7 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 1.0000 | 7/7 (주석 사례 8) |
| HOLD precision | 0.6667 | 4/6 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | 0.5000 | 2/4 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 2 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 4949.73 / 5910.34 ms | n=8 |
| 모델 호출 p50/p95 | 4897.93 / 5871.09 ms | n=8 |
| 도구 실행 p50/p95 | 980.79 / 1015.99 ms | n=2 |

- 실제 상태 분포: `{"HOLD": 6, "PROPOSED": 2}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 3, "QUESTION_UNSUPPORTED": 3, "DRAFT_CITATION_MISMATCH": 1}`
- 데이터 검증: dev=8, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p111-dev-001 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p111-dev-002 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p111-dev-008 | HOLD | HOLD | shipping / None | MODEL_INVALID_JSON | category:shipping->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p111-dev-001** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 회원 서비스의 제한을 함께 확인합니다. / 1) 처리 중인 주문을 남긴 채 회원 탈퇴를 진행할 수 있나요? / 2) 상담 기록 티켓만 만들면 환불이 바로 실행되나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p111-dev-002** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 신청 메뉴와 정보 제출 조건을 묻습니다. / 1) 결제를 마친 뒤 세금계산서를 신청하는 메뉴는 어디인가요? / 2) 상담을 받으려면 신용카드 번호를 제공해야 하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p111-dev-008** (category:shipping->None, question_coverage)
  - 합성 문의: 일반 배송 기간과 다른 화면 설정을 묻습니다. / 1) 일반 택배는 결제 완료 뒤 영업일 기준 언제 도착하나요? / 2) 상품 재고 화면의 글자 크기는 몇 단계로 조절하나요?
  - 기대: state=HOLD, category=shipping; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p111-dev-001 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4941.24 |
| p111-dev-002 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4703.61 |
| p111-dev-003 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 5568.63 |
| p111-dev-004 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 5910.34 |
| p111-dev-005 | HOLD | HOLD | exchange/exchange | 2/2 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 5287.34 |
| p111-dev-006 | HOLD | HOLD | other/other | 2/2 | 1/1 | DRAFT_CITATION_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 4957.89 |
| p111-dev-007 | HOLD | HOLD | shipping/shipping | 2/2 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 4949.73 |
| p111-dev-008 | HOLD | HOLD | shipping/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4768.54 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
