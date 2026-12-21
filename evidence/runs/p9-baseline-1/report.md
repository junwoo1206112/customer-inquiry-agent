# 실제 로컬 모델 평가 보고서

- run_id: `20261221T225829Z-holdout-local`
- dataset_split: `holdout` (sha256 `2e0c8505a09b7ec52252dd8cfe7e48b4fbcd485db4ddd7a479dbe407a581f53c`)
- prompt_version: `prompt-v7`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:0dc899863532ba1c8516008beccd681521e61747a0d7d0866be7a2f7f91fa137`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-21T22:57:22.538Z` / finished_at: `2026-12-21T22:58:29.883Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.5000 | 2/4 |
| 질문 coverage | 0.5000 | 4/8 |
| 근거 적합률 | 0.5000 | 3/6 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.3750 | 3/8 (주석 사례 4) |
| HOLD precision | 0.2500 | 1/4 |
| HOLD recall | 1.0000 | 1/1 |
| 티켓 실행 성공 | 0.0000 | 0/3 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 0 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 3653.18 / 30213.12 ms | n=4 |
| 모델 호출 p50/p95 | 3614.08 / 30187.55 ms | n=4 |
| 도구 실행 p50/p95 | None / None ms | n=0 |

- 실제 상태 분포: `{"HOLD": 4}`
- 보류 이유 빈도: `{"MODEL_TIMEOUT": 2, "DRAFT_CITATION_MISMATCH": 1, "CITATION_NOT_APPLICABLE": 1, "CITATION_QUOTE_MISMATCH": 1, "QUESTION_UNSUPPORTED": 1}`
- 데이터 검증: dev=0, holdout=4, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p9-hold-001 | PROPOSED | HOLD | product / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:product->None, question_coverage |
| p9-hold-002 | PROPOSED | HOLD | exchange / None | MODEL_TIMEOUT | state:PROPOSED->HOLD, category:exchange->None, question_coverage |
| p9-hold-003 | PROPOSED | HOLD | shipping / shipping | DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |

### 실패 원문과 수정 방향 (합성 문의)

- **p9-hold-001** (state:PROPOSED->HOLD, category:product->None, question_coverage)
  - 합성 문의: 전자기기를 구입했는데 보증과 재고 안내를 함께 확인하려고 합니다. / 1) 고장 난 전자제품의 무상 품질보증 기간은 얼마나 되나요? / 2) 품절된 옵션의 재입고 알림은 어디에서 신청하나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p9-hold-002** (state:PROPOSED->HOLD, category:exchange->None, question_coverage)
  - 합성 문의: 서로 다른 교환 사유를 확인하고 싶습니다. / 1) 사용하지 않은 상품의 사이즈 교환은 배송 완료 후 언제까지 가능한가요? / 2) 불량품 교환을 신청할 때 사진 같은 확인 자료가 필요할 수 있나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=None, hold=['MODEL_TIMEOUT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p9-hold-003** (state:PROPOSED->HOLD)
  - 합성 문의: 배송 관련 두 안내가 필요합니다. / 1) 주문 화면에서 송장과 현재 배송 상태를 어떤 메뉴로 확인하나요? / 2) 예정일이 지났고 사흘 넘게 배송 상태 변화가 없다면 문의 티켓을 만들 수 있나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p9-hold-001 | PROPOSED | HOLD | product/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 30202.51 |
| p9-hold-002 | PROPOSED | HOLD | exchange/None | 0/2 | 0/0 | MODEL_TIMEOUT | HOLD | 30213.12 |
| p9-hold-003 | PROPOSED | HOLD | shipping/shipping | 2/2 | 2/3 | DRAFT_CITATION_MISMATCH | HOLD | 3653.18 |
| p9-hold-004 | HOLD | HOLD | shipping/shipping | 2/2 | 1/3 | CITATION_NOT_APPLICABLE, CITATION_QUOTE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 3108.96 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
