# 실제 로컬 모델 평가 보고서

- run_id: `20261229T111211Z-holdout-local`
- dataset_split: `holdout` (sha256 `ea065dfdec2a4fb81564b131b1f46e23f94daba9b772d29f54da857dbb1e784d`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1+component-repair-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:9fb2c48c27ea812a2c47ed66782f18a5ad72d92e5e2ce3e410b9fd51f21a66d4`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-29T11:10:47.386Z` / finished_at: `2026-12-29T11:12:11.917Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.2500 | 2/8 |
| 질문 coverage | 0.3125 | 5/16 |
| 근거 적합률 | 1.0000 | 6/6 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 1.0000 | 6/6 (주석 사례 8) |
| HOLD precision | 0.6667 | 4/6 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | 0.5000 | 2/4 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 2 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 10430.32 / 12075.06 ms | n=8 |
| 모델 호출 p50/p95 | 10375.91 / 12016.79 ms | n=8 |
| 도구 실행 p50/p95 | 781.92 / 783.27 ms | n=2 |

- 실제 상태 분포: `{"PROPOSED": 2, "HOLD": 6}`
- 보류 이유 빈도: `{"MODEL_STATUS_CONTRACT_MISMATCH": 1, "QUESTION_UNSUPPORTED": 1, "MODEL_INVALID_JSON": 5, "OUT_OF_EVIDENCE_CONTRACT": 4}`
- 데이터 검증: dev=0, holdout=8, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p19-hold-002 | PROPOSED | HOLD | refund / refund | MODEL_STATUS_CONTRACT_MISMATCH, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p19-hold-003 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p19-hold-004 | PROPOSED | PROPOSED | other / shipping | - | category:other->shipping |
| p19-hold-005 | HOLD | HOLD | other / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:other->None, question_coverage |
| p19-hold-006 | HOLD | HOLD | other / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:other->None, question_coverage |
| p19-hold-007 | HOLD | HOLD | other / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:other->None, question_coverage |
| p19-hold-008 | HOLD | HOLD | other / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:other->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p19-hold-002** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 1) 미개봉 물품의 환불 요청 기한을 배송 완료일 기준으로 알려주세요. / 2) 포장을 개봉해 사용한 물품은 단순 변심 환불이 가능한가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['MODEL_STATUS_CONTRACT_MISMATCH', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p19-hold-003** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 1) 로그인 비밀번호를 잊었을 때 새로 설정할 수 있는 메뉴를 알려주세요. / 2) 미개봉 상품은 구매 후 환불 요청이 가능한 기간이 얼마인가요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p19-hold-004** (category:other->shipping)
  - 합성 문의: 1) 송장 번호를 볼 수 있는 배송 조회 화면의 위치가 궁금합니다. / 2) 개봉한 제품에 불량이 있을 때도 환불 요청이 가능한가요?
  - 기대: state=PROPOSED, category=other; 실제: state=PROPOSED, category=shipping, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p19-hold-005** (category:other->None, question_coverage)
  - 합성 문의: 1) 비밀번호를 분실했는데 로그인 화면에서 어떻게 다시 설정하나요? / 2) 현금영수증을 발급받으려면 어떤 메뉴를 이용하나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p19-hold-006** (category:other->None, question_coverage)
  - 합성 문의: 1) 미개봉 상태로 보관한 상품은 환불 신청을 언제까지 하나요? / 2) 색상이 다른 제품으로 교환할 때 왕복 운임은 누가 부담하나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p19-hold-007** (category:other->None, question_coverage)
  - 합성 문의: 1) 주문에 쿠폰을 나중에 적용할 수 있는지 안내해 주세요. / 2) 신용카드와 계좌이체 외에 이용할 수 있는 결제 수단이 있나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p19-hold-008** (category:other->None, question_coverage)
  - 합성 문의: 1) 전자제품 품질보증 기간과 적용 기준이 궁금합니다. / 2) 발송된 물건의 배송지 주소를 바꾸는 절차를 알려주세요.
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p19-hold-001 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 8131.73 |
| p19-hold-002 | PROPOSED | HOLD | refund/refund | 1/2 | 2/2 | MODEL_STATUS_CONTRACT_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 7952.59 |
| p19-hold-003 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 10430.32 |
| p19-hold-004 | PROPOSED | PROPOSED | other/shipping | 2/2 | 2/2 | - | EXECUTED | 11835.58 |
| p19-hold-005 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 9421.64 |
| p19-hold-006 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 12075.06 |
| p19-hold-007 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 10596.92 |
| p19-hold-008 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 11901.48 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
