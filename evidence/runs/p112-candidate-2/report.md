# 실제 로컬 모델 평가 보고서

- run_id: `20261222T200003Z-dev-local`
- dataset_split: `dev` (sha256 `24acf5f947c17c64e961cecc46240ac35f0b94ebd59d5764a93abf348faebe06`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1+supported-status-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:a3fda8a2c9e79b956287129db98402d249af279fd0bfe3309f3c27f60f1dd3b4`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-22T19:59:38.723Z` / finished_at: `2026-12-22T20:00:03.310Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.8000 | 4/5 |
| 질문 coverage | 0.6000 | 6/10 |
| 근거 적합률 | 1.0000 | 6/6 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 1.0000 | 6/6 (주석 사례 5) |
| HOLD precision | 0.4000 | 2/5 |
| HOLD recall | 1.0000 | 2/2 |
| 티켓 실행 성공 | 0.0000 | 0/3 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 0 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 4641.45 / 5630.64 ms | n=5 |
| 모델 호출 p50/p95 | 4589.77 / 5587.53 ms | n=5 |
| 도구 실행 p50/p95 | None / None ms | n=0 |

- 실제 상태 분포: `{"HOLD": 5}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 1, "QUESTION_UNSUPPORTED": 4, "DRAFT_CITATION_MISMATCH": 1}`
- 데이터 검증: dev=5, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p112-dev-001 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p112-dev-002 | PROPOSED | HOLD | shipping / shipping | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p112-dev-003 | PROPOSED | HOLD | shipping / shipping | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p112-dev-001** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 회원 계정과 결제 메뉴를 확인합니다. / 1) 아직 처리 중인 주문이 있을 때 회원 탈퇴가 허용되나요? / 2) 현금영수증은 어느 메뉴에서 신청할 수 있나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p112-dev-002** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 발송 후 주소와 지연 절차를 확인합니다. / 1) 상품 발송이 끝난 다음 주소를 바꿀 수 있나요? / 2) 배송 예정일이 지나고 3영업일 동안 상태가 그대로면 어떤 절차를 밟나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p112-dev-003** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 주소 변경과 도서산간 기간을 묻습니다. / 1) 이미 발송된 택배의 수령 주소를 수정할 수 있나요? / 2) 도서산간 지역 배송 기간은 일반 배송보다 얼마나 더 걸리나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p112-dev-001 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4540.21 |
| p112-dev-002 | PROPOSED | HOLD | shipping/shipping | 1/2 | 2/2 | QUESTION_UNSUPPORTED | HOLD | 5630.64 |
| p112-dev-003 | PROPOSED | HOLD | shipping/shipping | 1/2 | 2/2 | QUESTION_UNSUPPORTED | HOLD | 5386.02 |
| p112-dev-004 | HOLD | HOLD | exchange/exchange | 2/2 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 4094.56 |
| p112-dev-005 | HOLD | HOLD | other/other | 2/2 | 1/1 | DRAFT_CITATION_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 4641.45 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
