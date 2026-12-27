# 실제 로컬 모델 평가 보고서

- run_id: `20261227T114702Z-dev-local`
- dataset_split: `dev` (sha256 `969812fdc15f900d8c3b0b5b81ea60ecf34b9ca889745d8564a4a0349fc3d2ca`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:09542f145b4b7f34c74ea83115e0840aadc81e593ac78afe178f934d44ff6dc3`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-27T11:46:36.032Z` / finished_at: `2026-12-27T11:47:02.112Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.6667 | 4/6 |
| 질문 coverage | 0.6667 | 8/12 |
| 근거 적합률 | 1.0000 | 7/7 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 1.0000 | 7/7 (주석 사례 6) |
| HOLD precision | 1.0000 | 3/3 |
| HOLD recall | 1.0000 | 3/3 |
| 티켓 실행 성공 | 1.0000 | 3/3 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 3 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 4080.86 / 4610.53 ms | n=6 |
| 모델 호출 p50/p95 | 4048.47 / 4583.64 ms | n=6 |
| 도구 실행 p50/p95 | 477.23 / 531.56 ms | n=3 |

- 실제 상태 분포: `{"PROPOSED": 3, "HOLD": 3}`
- 보류 이유 빈도: `{"DRAFT_CITATION_MISMATCH": 1, "OUT_OF_EVIDENCE_CONTRACT": 3, "QUESTION_UNSUPPORTED": 1, "MODEL_INVALID_JSON": 2}`
- 데이터 검증: dev=6, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p1201-dev-004 | HOLD | HOLD | other / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:other->None, question_coverage |
| p1201-dev-005 | HOLD | HOLD | other / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:other->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p1201-dev-004** (category:other->None, question_coverage)
  - 합성 문의: 아래 두 가지를 문의드립니다. / 1) 받은 상품에 흠집이 있으면 몇 일 안에 교환 요청이 가능한가요? / 2) 결제할 때 계좌이체도 사용할 수 있나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p1201-dev-005** (category:other->None, question_coverage)
  - 합성 문의: 두 가지 시간을 알고 싶습니다. / 1) 고객센터 전화 상담이 시작되는 시각은 몇 시인가요? / 2) 반품 접수 후 회수 예정일은 보통 언제 안내되나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p1201-dev-001 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 4436.23 |
| p1201-dev-002 | HOLD | HOLD | other/other | 2/2 | 1/1 | DRAFT_CITATION_MISMATCH, OUT_OF_EVIDENCE_CONTRACT, QUESTION_UNSUPPORTED | HOLD | 3375.51 |
| p1201-dev-003 | PROPOSED | PROPOSED | refund/refund | 2/2 | 2/2 | - | EXECUTED | 4610.53 |
| p1201-dev-004 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 4080.86 |
| p1201-dev-005 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 3373.96 |
| p1201-dev-006 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 4445.83 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
