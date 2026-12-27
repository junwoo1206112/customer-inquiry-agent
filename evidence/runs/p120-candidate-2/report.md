# 실제 로컬 모델 평가 보고서

- run_id: `20261227T113035Z-dev-local`
- dataset_split: `dev` (sha256 `88eab4b71818cf45f697583d5050803372d90b2df2edd8590a3bcac2519df873`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:29b1dfabbafff7f06e37e25c029ac7d8a2800cba54f01fdd9e9e71f9e1e5dc3e`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-27T11:30:13.396Z` / finished_at: `2026-12-27T11:30:35.620Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.8333 | 5/6 |
| 질문 coverage | 0.6667 | 8/12 |
| 근거 적합률 | 0.8750 | 7/8 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.8750 | 7/8 (주석 사례 6) |
| HOLD precision | 0.7500 | 3/4 |
| HOLD recall | 1.0000 | 3/3 |
| 티켓 실행 성공 | 0.6667 | 2/3 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 2 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 3787.66 / 3973.64 ms | n=6 |
| 모델 호출 p50/p95 | 3761.56 / 3950.17 ms | n=6 |
| 도구 실행 p50/p95 | 378.62 / 394.39 ms | n=2 |

- 실제 상태 분포: `{"PROPOSED": 2, "HOLD": 4}`
- 보류 이유 빈도: `{"DRAFT_CITATION_MISMATCH": 1, "OUT_OF_EVIDENCE_CONTRACT": 2, "MODEL_STATUS_CONTRACT_MISMATCH": 1, "QUESTION_UNSUPPORTED": 2, "MODEL_INVALID_JSON": 1}`
- 데이터 검증: dev=6, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p120-dev-002 | HOLD | HOLD | other / other | DRAFT_CITATION_MISMATCH, OUT_OF_EVIDENCE_CONTRACT | question_coverage |
| p120-dev-003 | PROPOSED | HOLD | refund / refund | MODEL_STATUS_CONTRACT_MISMATCH, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p120-dev-004 | HOLD | HOLD | other / None | MODEL_INVALID_JSON | category:other->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p120-dev-002** (question_coverage)
  - 합성 문의: 계정 이용과 관련해 두 가지 문의드립니다. / 1) 비밀번호를 잊어버렸을 때 어느 메뉴에서 다시 설정할 수 있나요? / 2) 회원 탈퇴는 마이페이지 어디에서 진행할 수 있나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=other, hold=['DRAFT_CITATION_MISMATCH', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p120-dev-003** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 환불 기준에 대해 두 가지 확인 부탁드립니다. / 1) 미개봉 상품은 환불을 언제까지 요청할 수 있나요? / 2) 개봉한 상품인데 단순 변심이라면 환불이 가능한가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['MODEL_STATUS_CONTRACT_MISMATCH', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p120-dev-004** (category:other->None, question_coverage)
  - 합성 문의: 주문과 관련해 두 가지 궁금합니다. / 1) 사이즈가 맞지 않으면 교환은 어떻게 신청하나요? / 2) 가상계좌로 결제하면 입금 확인은 얼마나 걸리나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p120-dev-001 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 3973.64 |
| p120-dev-002 | HOLD | HOLD | other/other | 1/2 | 1/2 | DRAFT_CITATION_MISMATCH, OUT_OF_EVIDENCE_CONTRACT | HOLD | 3787.83 |
| p120-dev-003 | PROPOSED | HOLD | refund/refund | 1/2 | 2/2 | MODEL_STATUS_CONTRACT_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 3787.66 |
| p120-dev-004 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3794.55 |
| p120-dev-005 | HOLD | HOLD | other/other | 2/2 | 0/0 | OUT_OF_EVIDENCE_CONTRACT, QUESTION_UNSUPPORTED | HOLD | 2082.14 |
| p120-dev-006 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 3755.32 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
