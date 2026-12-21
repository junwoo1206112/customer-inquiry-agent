# 실제 로컬 모델 평가 보고서

- run_id: `20261221T050524Z-dev-local`
- dataset_split: `dev` (sha256 `509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53`)
- prompt_version: `prompt-v7`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:6f0a4baa5f50526ad95cf9c146ebf2cfd9d60fd39dd38276a8ce382c0a9d2d2b`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-21T04:59:16.108Z` / finished_at: `2026-12-21T05:05:24.113Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.4000 | 2/5 |
| 질문 coverage | 0.4000 | 4/10 |
| 근거 적합률 | 0.6667 | 4/6 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.3636 | 4/11 (주석 사례 5) |
| HOLD precision | 0.2000 | 1/5 |
| HOLD recall | 1.0000 | 1/1 |
| 티켓 실행 성공 | 0.0000 | 0/4 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 0 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 120189.15 / 120198.87 ms | n=5 |
| 모델 호출 p50/p95 | 120173.11 / 120183.51 ms | n=5 |
| 도구 실행 p50/p95 | None / None ms | n=0 |

- 실제 상태 분포: `{"HOLD": 5}`
- 보류 이유 빈도: `{"MODEL_TIMEOUT": 3, "CITATION_NOT_APPLICABLE": 2, "DRAFT_CITATION_MISMATCH": 2, "NO_TICKET_ACTION": 1}`
- 데이터 검증: dev=5, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| dev-017 | HOLD | HOLD | refund / None | MODEL_TIMEOUT | category:refund->None, question_coverage |
| dev-021 | PROPOSED | HOLD | shipping / shipping | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| dev-022 | PROPOSED | HOLD | refund / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:refund->None, question_coverage |
| dev-023 | PROPOSED | HOLD | shipping / shipping | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |
| dev-024 | PROPOSED | HOLD | exchange / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:exchange->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **dev-017** (category:refund->None, question_coverage)
  - 합성 문의: 환불 기간과 매장 주차 요금을 함께 알고 싶습니다. / 1) 미개봉 상품 환불 기간은 얼마인가요? / 2) 매장 주차 요금은 무료인가요?
  - 기대: state=HOLD, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-021** (state:PROPOSED->HOLD)
  - 합성 문의: 주문 상세에서 송장 번호는 어디서 조회할 수 있나요? 배송 예정일이 지났고 상태 변화가 없으면 어떻게 문의하나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-022** (state:PROPOSED->HOLD, category:refund->None, question_coverage)
  - 합성 문의: 미개봉 상품은 배송 완료 후 며칠 안에 환불 요청할 수 있나요? 환불 요청 뒤 회수와 검수 절차는 얼마나 걸리나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-023** (state:PROPOSED->HOLD)
  - 합성 문의: 일반 택배는 결제 뒤 보통 며칠 안에 도착하나요? 배송 예정일이 지나고 상태가 계속 그대로라면 어디에 문의하나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-024** (state:PROPOSED->HOLD, category:exchange->None, question_coverage)
  - 합성 문의: 미사용 상품의 색상 교환은 수령 후 언제까지 신청할 수 있나요? 오배송된 물건도 무상 교환을 요청할 수 있나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| dev-017 | HOLD | HOLD | refund/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120197.87 |
| dev-021 | PROPOSED | HOLD | shipping/shipping | 2/2 | 2/3 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | HOLD | 3845.02 |
| dev-022 | PROPOSED | HOLD | refund/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120198.87 |
| dev-023 | PROPOSED | HOLD | shipping/shipping | 2/2 | 2/3 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 3436.17 |
| dev-024 | PROPOSED | HOLD | exchange/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 120189.15 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
