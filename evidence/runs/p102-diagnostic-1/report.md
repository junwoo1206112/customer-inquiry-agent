# 실제 로컬 모델 평가 보고서

- run_id: `20261222T145339Z-dev-local`
- dataset_split: `dev` (sha256 `c3295d13a78e2bb25fcae8356a13913a6b8810c2587e931cf20a505df7b34c4a`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:28b6fbf5e8a5226213bcbaee831670624b3bbceb4ed654709fcb5e0eb4227c17`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-22T14:53:00.697Z` / finished_at: `2026-12-22T14:53:39.712Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.5714 | 4/7 |
| 질문 coverage | 0.5000 | 7/14 |
| 근거 적합률 | 0.7143 | 5/7 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.7143 | 5/7 (주석 사례 7) |
| HOLD precision | 0.3333 | 2/6 |
| HOLD recall | 1.0000 | 2/2 |
| 티켓 실행 성공 | 0.2000 | 1/5 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 1 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 4479.31 / 11511.18 ms | n=7 |
| 모델 호출 p50/p95 | 4426.56 / 11484.41 ms | n=7 |
| 도구 실행 p50/p95 | 879.13 / 879.13 ms | n=1 |

- 실제 상태 분포: `{"HOLD": 6, "PROPOSED": 1}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 3, "CITATION_NOT_APPLICABLE": 2, "DRAFT_CITATION_MISMATCH": 2, "NO_CITATIONS_FOR_SUPPORTED": 2, "QUESTION_UNSUPPORTED": 2}`
- 데이터 검증: dev=7, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p102-dev-001 | PROPOSED | HOLD | product / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:product->None, question_coverage |
| p102-dev-003 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| p102-dev-004 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED | state:PROPOSED->HOLD |
| p102-dev-005 | PROPOSED | HOLD | other / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:other->None, question_coverage |
| p102-dev-007 | HOLD | HOLD | exchange / None | MODEL_INVALID_JSON | category:exchange->None, question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **p102-dev-001** (state:PROPOSED->HOLD, category:product->None, question_coverage)
  - 합성 문의: 전자제품 구매 후 혜택과 보증을 확인합니다. / 1) 결제를 마친 주문의 쿠폰을 새 쿠폰으로 다시 지정할 수 있나요? / 2) 전자제품의 무상 품질보증은 구매일에서 얼마 동안 적용되나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p102-dev-003** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 개봉한 물건의 변심 환불과 처리 일정을 문의합니다. / 1) 상품 포장을 이미 개봉했는데 단순 변심만으로 환불 접수가 가능한가요? / 2) 환불 접수 뒤 회수·검수가 끝나면 결제 수단으로 돌아오는 데 며칠이 걸리나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH', 'NO_CITATIONS_FOR_SUPPORTED', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p102-dev-004** (state:PROPOSED->HOLD)
  - 합성 문의: 미개봉 물건의 환불 신청과 처리 일정을 문의합니다. / 1) 미개봉 상품은 배송 완료일로부터 7일 안에 환불을 요청할 수 있나요? / 2) 환불 접수 뒤 회수·검수가 끝나면 결제 수단으로 돌아오는 데 며칠이 걸리나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH', 'NO_CITATIONS_FOR_SUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p102-dev-005** (state:PROPOSED->HOLD, category:other->None, question_coverage)
  - 합성 문의: 상담 절차에서 실제로 처리되는 범위를 확인합니다. / 1) 문의 티켓을 만들기만 하면 결제나 배송 변경이 실제로 실행되나요? / 2) 상담할 때 주민등록번호나 카드 번호 같은 민감한 개인정보를 제출해야 하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p102-dev-007** (category:exchange->None, question_coverage)
  - 합성 문의: 교환 절차와 수선 부품 현황을 함께 문의합니다. / 1) 받은 상품에 불량이 있다면 교환을 요청하는 절차가 있나요? / 2) 교환 수선용 부품의 현재 재고 개수를 상품 상세에서 볼 수 있나요?
  - 기대: state=HOLD, category=exchange; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p102-dev-001 | PROPOSED | HOLD | product/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 11511.18 |
| p102-dev-002 | PROPOSED | PROPOSED | product/product | 2/2 | 2/2 | - | EXECUTED | 4479.31 |
| p102-dev-003 | PROPOSED | HOLD | refund/refund | 1/2 | 1/2 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED, QUESTION_UNSUPPORTED | HOLD | 4636.94 |
| p102-dev-004 | PROPOSED | HOLD | refund/refund | 2/2 | 1/2 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_CITATIONS_FOR_SUPPORTED | HOLD | 4840.2 |
| p102-dev-005 | PROPOSED | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 3881.64 |
| p102-dev-006 | HOLD | HOLD | shipping/shipping | 2/2 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 3960.71 |
| p102-dev-007 | HOLD | HOLD | exchange/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 4425.73 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
