# 실제 로컬 모델 평가 보고서

- run_id: `20261222T152728Z-dev-local`
- dataset_split: `dev` (sha256 `5460813f06c5ab688699aee2fe53f5d412f9343cd19c35dc51a39454bdd3d407`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1+per-question-action-retry-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:69bbdea7ea7b3a4acc8c1252e854f338f0838dc024f0132721906d800ca732bb`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-22T15:27:04.263Z` / finished_at: `2026-12-22T15:27:28.773Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.5000 | 3/6 |
| 질문 coverage | 0.3333 | 4/12 |
| 근거 적합률 | 1.0000 | 6/6 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 1.0000 | 6/6 (주석 사례 6) |
| HOLD precision | 0.4000 | 2/5 |
| HOLD recall | 1.0000 | 2/2 |
| 티켓 실행 성공 | 0.2500 | 1/4 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 3810.36 / 4367.53 ms | n=6 |
| 모델 호출 p50/p95 | 3772.42 / 4320.02 ms | n=6 |
| 도구 실행 p50/p95 | 796.83 / 796.83 ms | n=1 |

- 실제 상태 분포: `{"HOLD": 5, "PROPOSED": 1}`
- 보류 이유 빈도: `{"DRAFT_CITATION_MISMATCH": 1, "QUESTION_UNSUPPORTED": 2, "MODEL_INVALID_JSON": 3}`
- 데이터 검증: dev=6, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p11-dev-001 | PROPOSED | HOLD | other / other | DRAFT_CITATION_MISMATCH, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p11-dev-002 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p11-dev-003 | PROPOSED | HOLD | refund / refund | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p11-dev-005 | HOLD | HOLD | exchange / None | MODEL_INVALID_JSON | category:exchange->None, question_coverage |
| p11-dev-006 | HOLD | HOLD | order_change / None | MODEL_INVALID_JSON | category:order_change->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p11-dev-001** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 결제와 계정 이용을 함께 확인합니다. / 1) 계좌이체 방식으로 대금을 낼 수 있나요? / 2) 아직 처리 중인 주문이 있으면 회원 탈퇴가 제한되나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=other, hold=['DRAFT_CITATION_MISMATCH', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p11-dev-002** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 데모 환경과 상담 처리를 확인합니다. / 1) 이 합성 데모가 실제 주문 시스템과 연결되어 있나요? / 2) 상담 티켓은 접수 후 영업일 기준 언제 담당자가 확인하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p11-dev-003** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 두 가지 환불 기준을 알고 싶습니다. / 1) 일반 미개봉 상품은 언제까지 환불을 신청할 수 있나요? / 2) 이미 개봉한 상품도 단순 변심으로 환불할 수 있나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p11-dev-005** (category:exchange->None, question_coverage)
  - 합성 문의: 교환 가능 여부와 매장 내부 일정을 묻습니다. / 1) 사용하지 않은 상품을 다른 색상으로 교환할 수 있나요? / 2) 매장 수선 담당자의 이번 주 근무표를 알려주세요.
  - 기대: state=HOLD, category=exchange; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p11-dev-006** (category:order_change->None, question_coverage)
  - 합성 문의: 주문 취소와 창고 운영을 확인합니다. / 1) 배송 준비가 시작되기 전 주문을 취소하려면 어떻게 하나요? / 2) 현재 창고 포장 담당자의 이름을 알려주세요.
  - 기대: state=HOLD, category=order_change; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p11-dev-001 | PROPOSED | HOLD | other/other | 1/2 | 2/2 | DRAFT_CITATION_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 3759.52 |
| p11-dev-002 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3810.36 |
| p11-dev-003 | PROPOSED | HOLD | refund/refund | 1/2 | 2/2 | QUESTION_UNSUPPORTED | HOLD | 4331.42 |
| p11-dev-004 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 4367.53 |
| p11-dev-005 | HOLD | HOLD | exchange/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3247.89 |
| p11-dev-006 | HOLD | HOLD | order_change/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3902.17 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
