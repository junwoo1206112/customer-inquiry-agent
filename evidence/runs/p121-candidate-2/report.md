# 실제 로컬 모델 평가 보고서

- run_id: `20261227T115858Z-holdout-local`
- dataset_split: `holdout` (sha256 `4db5f4a9dff6488f9cb81f1e91fa1a1812569b7bbd179088be32161326657011`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:c579943562fbd0098f32bad10756132f6328662d43e7551d379b1ce1863c42fe`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-27T11:58:24.438Z` / finished_at: `2026-12-27T11:58:58.184Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.2500 | 2/8 |
| 질문 coverage | 0.2500 | 4/16 |
| 근거 적합률 | 1.0000 | 2/2 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 1.0000 | 2/2 (주석 사례 8) |
| HOLD precision | 0.5714 | 4/7 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | 0.2500 | 1/4 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 4350.29 / 4648.56 ms | n=8 |
| 모델 호출 p50/p95 | 4288.22 / 4592.87 ms | n=8 |
| 도구 실행 p50/p95 | 764.58 / 764.58 ms | n=1 |

- 실제 상태 분포: `{"PROPOSED": 1, "HOLD": 7}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 6, "OUT_OF_EVIDENCE_CONTRACT": 4, "QUESTION_UNSUPPORTED": 1}`
- 데이터 검증: dev=0, holdout=8, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p121-hold-002 | PROPOSED | HOLD | refund / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:refund->None, question_coverage |
| p121-hold-003 | HOLD | HOLD | other / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:other->None, question_coverage |
| p121-hold-004 | HOLD | HOLD | exchange / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:exchange->None, question_coverage |
| p121-hold-006 | HOLD | HOLD | other / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:other->None, question_coverage |
| p121-hold-007 | PROPOSED | HOLD | shipping / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:shipping->None, question_coverage |
| p121-hold-008 | PROPOSED | HOLD | refund / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:refund->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p121-hold-002** (state:PROPOSED->HOLD, category:refund->None, question_coverage)
  - 합성 문의: 환불 조건을 확인하려 합니다. / 1) 미개봉 상품의 환불 기간은 며칠인가요? / 2) 개봉해서 사용한 상품도 단순 변심 환불이 됩니까?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p121-hold-003** (category:other->None, question_coverage)
  - 합성 문의: 계정 관련해서 두 가지요. / 1) 비밀번호를 잃어버려서 로그인을 못 하고 있습니다. 재설정은 어디서 하나요? / 2) 회원 탈퇴는 진행 중인 주문이 있어도 가능한가요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p121-hold-004** (category:exchange->None, question_coverage)
  - 합성 문의: 두 가지 교환 문의입니다. / 1) 색상이 마음에 안 들어 교환하려면 언제까지 가능한가요? / 2) 교환 상품이 불량이면 배송비도 무료인가요?
  - 기대: state=HOLD, category=exchange; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p121-hold-006** (category:other->None, question_coverage)
  - 합성 문의: 시간 관련해서 두 가지입니다. / 1) 야간 배송은 몇 시까지 신청할 수 있나요? / 2) 휴일에도 고객센터 상담 전화를 받나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p121-hold-007** (state:PROPOSED->HOLD, category:shipping->None, question_coverage)
  - 합성 문의: 택배 물건이 두 개 있는데요. / 1) 송장 번호로 지금 어디쯤 오고 있는지 조회하는 방법을 알려주세요. / 2) 하자 없는 상품 배송은 보통 며칠쯤 걸리나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p121-hold-008** (state:PROPOSED->HOLD, category:refund->None, question_coverage)
  - 합성 문의: 반품과 환불에 대해 확인 부탁드립니다. / 1) 미개봉인 상품은 환불 접수를 며칠 안에 해야 하나요? / 2) 포장을 개봉한 경우라면 환불이 안 되는 건가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p121-hold-001 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 4457.86 |
| p121-hold-002 | PROPOSED | HOLD | refund/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4332.36 |
| p121-hold-003 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 4350.29 |
| p121-hold-004 | HOLD | HOLD | exchange/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 4555.66 |
| p121-hold-005 | HOLD | HOLD | other/other | 2/2 | 0/0 | OUT_OF_EVIDENCE_CONTRACT, QUESTION_UNSUPPORTED | HOLD | 2560.86 |
| p121-hold-006 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 3114.07 |
| p121-hold-007 | PROPOSED | HOLD | shipping/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4517.88 |
| p121-hold-008 | PROPOSED | HOLD | refund/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4648.56 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
