# 실제 로컬 모델 평가 보고서

- run_id: `20261222T100819Z-dev-local`
- dataset_split: `dev` (sha256 `67e706b697f203d4169de75b68edbb12d7d4449d000eda479e6b6c98860b35ad`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:792f75f931f051b0fb854b54034e586e7cf3f95652e4332131112c8db924260e`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-22T10:07:29.312Z` / finished_at: `2026-12-22T10:08:19.533Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.8000 | 4/5 |
| 질문 coverage | 0.7000 | 7/10 |
| 근거 적합률 | 0.7143 | 5/7 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.7143 | 5/7 (주석 사례 5) |
| HOLD precision | 0.5000 | 2/4 |
| HOLD recall | 1.0000 | 2/2 |
| 티켓 실행 성공 | 0.3333 | 1/3 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 8837.78 / 16124.68 ms | n=5 |
| 모델 호출 p50/p95 | 8778.84 / 16085.29 ms | n=5 |
| 도구 실행 p50/p95 | 815.07 / 815.07 ms | n=1 |

- 실제 상태 분포: `{"PROPOSED": 1, "HOLD": 4}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 1, "CITATION_NOT_APPLICABLE": 2, "DRAFT_CITATION_MISMATCH": 2, "NO_CITATIONS_FOR_SUPPORTED": 1, "QUESTION_UNSUPPORTED": 3}`
- 데이터 검증: dev=5, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p101-dev-002 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p101-dev-003 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p101-dev-002** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 상담 기록의 역할과 확인 시점을 알고 싶습니다. / 1) 상담 티켓이 만들어지면 환불이나 배송 변경까지 자동으로 실행되나요? / 2) 접수된 상담 티켓은 영업일 기준 언제 담당자가 확인하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p101-dev-003** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 환불 안내 두 가지를 함께 확인합니다. / 1) 개봉한 상품을 단순 변심으로 돌려보내면 환불 요청이 가능한가요? / 2) 환불을 요청한 뒤 회수와 검수를 거쳐 처리되는 기간은 어떻게 되나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH', 'NO_CITATIONS_FOR_SUPPORTED', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p101-dev-001 | PROPOSED | PROPOSED | order_change/order_change | 2/2 | 2/2 | - | EXECUTED | 16124.68 |
| p101-dev-002 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 7917.55 |
| p101-dev-003 | PROPOSED | HOLD | refund/refund | 1/2 | 1/2 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED, QUESTION_UNSUPPORTED | HOLD | 8837.78 |
| p101-dev-004 | HOLD | HOLD | refund/refund | 2/2 | 1/2 | CITATION_NOT_APPLICABLE, QUESTION_UNSUPPORTED | HOLD | 9133.78 |
| p101-dev-005 | HOLD | HOLD | other/other | 2/2 | 1/1 | DRAFT_CITATION_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 6990.92 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
