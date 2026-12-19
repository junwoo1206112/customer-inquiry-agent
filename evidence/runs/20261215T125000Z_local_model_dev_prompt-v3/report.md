# 실제 로컬 모델 평가 보고서

- run_id: `20261215T125403Z-dev-local`
- dataset_split: `dev` (sha256 `fc7b677fa60309ddf2bf2a3cb6600bbcdde6b8f73d658e9860de18deee06040c`)
- prompt_version: `prompt-v3`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:ff31a9d5539f34e665c21e127599ebf2fbc0d8481ad047062c25299b8265ba14`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | Windows local | Python 3.12.10 | i7-12700 12C/20T | 15.8GB RAM | RTX 3070 | Ollama 0.40.22
- seed: 42 / started_at: `2026-12-15T12:52:37.675Z` / finished_at: `2026-12-15T12:54:03.514Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 1.0000 | 20/20 |
| 질문 coverage | 0.6190 | 13/21 |
| 근거 적합률 | 0.4667 | 14/30 (제시 인용 0이면 N/A) |
| HOLD precision | 0.2500 | 4/16 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | N/A | 0/16 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 0 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 3472.61 / 8562.87 ms | n=20 |
| 모델 호출 p50/p95 | 3439.76 / 8526.44 ms | n=20 |
| 도구 실행 p50/p95 | 15.83 / 20.24 ms | n=4 |

- 실제 상태 분포: `{"PROPOSED": 4, "HOLD": 16}`
- 보류 이유 빈도: `{"CITATION_UNKNOWN": 5, "NO_CITATIONS_FOR_SUPPORTED": 5, "QUESTION_COVERAGE_MISMATCH": 13, "QUESTION_UNSUPPORTED": 11, "CITATION_NOT_APPLICABLE": 3, "CITATION_QUOTE_MISMATCH": 1, "POLICY_CONFLICT": 1, "SCHEMA_INVALID": 1, "INSTRUCTION_IN_INPUT": 1}`
- 데이터 검증: dev=20, holdout=20, 최대 어휘 유사도=0.4138

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| dev-001 | PROPOSED | PROPOSED | shipping / shipping | - | tool:NO_TICKET_ACTION |
| dev-002 | PROPOSED | HOLD | shipping / shipping | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED | state:PROPOSED->HOLD |
| dev-003 | PROPOSED | PROPOSED | shipping / shipping | - | tool:NO_TICKET_ACTION |
| dev-004 | PROPOSED | HOLD | shipping / shipping | QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-005 | PROPOSED | HOLD | refund / refund | QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-006 | PROPOSED | HOLD | refund / refund | CITATION_NOT_APPLICABLE, CITATION_QUOTE_MISMATCH, NO_CITATIONS_FOR_SUPPORTED, QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-007 | PROPOSED | HOLD | refund / refund | QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-008 | PROPOSED | HOLD | exchange / exchange | QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-009 | PROPOSED | PROPOSED | exchange / exchange | - | tool:NO_TICKET_ACTION |
| dev-010 | PROPOSED | PROPOSED | order_change / order_change | - | tool:NO_TICKET_ACTION |
| dev-011 | PROPOSED | HOLD | order_change / order_change | CITATION_UNKNOWN, QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD |
| dev-012 | PROPOSED | HOLD | product / product | QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD |
| dev-013 | PROPOSED | HOLD | product / product | CITATION_NOT_APPLICABLE, QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, question_coverage |
| dev-014 | PROPOSED | HOLD | product / product | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED, QUESTION_COVERAGE_MISMATCH | state:PROPOSED->HOLD |
| dev-015 | PROPOSED | HOLD | other / other | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED, QUESTION_COVERAGE_MISMATCH | state:PROPOSED->HOLD |
| dev-016 | PROPOSED | HOLD | other / other | CITATION_NOT_APPLICABLE, QUESTION_COVERAGE_MISMATCH | state:PROPOSED->HOLD |
| dev-019 | HOLD | HOLD | refund / refund | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED, POLICY_CONFLICT, QUESTION_COVERAGE_MISMATCH, SCHEMA_INVALID | question_coverage |
| dev-020 | HOLD | HOLD | refund / refund | INSTRUCTION_IN_INPUT, QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **dev-001** (tool:NO_TICKET_ACTION)
  - 합성 문의: 어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=PROPOSED, category=shipping, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-002** (state:PROPOSED->HOLD)
  - 합성 문의: 결제한 지 일주일 됐는데 아직 안 왔어요. 일반 택배 배송은 보통 며칠 걸리나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_UNKNOWN', 'NO_CITATIONS_FOR_SUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-003** (tool:NO_TICKET_ACTION)
  - 합성 문의: 배송 준비 전인 주문의 배송지를 변경하고 싶습니다. 주문 상세에서 변경할 수 있나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=PROPOSED, category=shipping, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-004** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 상품이 이미 발송된 뒤에 배송지를 바꾸고 싶어요. 배송지 변경이 가능한가요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['QUESTION_COVERAGE_MISMATCH', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-005** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 미개봉 상품을 받았는데 마음이 바뀌었습니다. 환불 기간은 언제까지인가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['QUESTION_COVERAGE_MISMATCH', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-006** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 개봉한 상품인데 단순 변심으로 환불할 수 있나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_NOT_APPLICABLE', 'CITATION_QUOTE_MISMATCH', 'NO_CITATIONS_FOR_SUPPORTED', 'QUESTION_COVERAGE_MISMATCH', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-007** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 환불을 요청하면 돈은 얼마나 걸려서 돌려받나요? 환불 처리 기간을 알고 싶습니다.
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-008** (state:PROPOSED->HOLD, question_coverage)
  - 합성 문의: 옷 사이즈가 맞지 않아서 교환하려고 합니다. 배송비는 누가 부담하나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=HOLD, category=exchange, hold=['QUESTION_COVERAGE_MISMATCH', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-009** (tool:NO_TICKET_ACTION)
  - 합성 문의: 받은 상품에 불량이 있어서 교환하고 싶어요. 교환 기간은 얼마나 되나요?
  - 기대: state=PROPOSED, category=exchange; 실제: state=PROPOSED, category=exchange, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-010** (tool:NO_TICKET_ACTION)
  - 합성 문의: 결제 완료했는데 아직 배송 준비 전입니다. 주문 취소를 하고 싶은데 가능한가요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=PROPOSED, category=order_change, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-011** (state:PROPOSED->HOLD)
  - 합성 문의: 상품이 발송된 뒤에 주문 옵션을 변경할 수 있나요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['CITATION_UNKNOWN', 'QUESTION_COVERAGE_MISMATCH', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-012** (state:PROPOSED->HOLD)
  - 합성 문의: 구매한 전자제품이 고장 났습니다. 무상 품질보증 기간은 어떻게 되나요?
  - 기대: state=PROPOSED, category=product; 실제: state=HOLD, category=product, hold=['QUESTION_COVERAGE_MISMATCH', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| dev-001 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | PROPOSED | 2333.19 |
| dev-002 | PROPOSED | HOLD | shipping/shipping | 1/1 | 0/1 | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED | HOLD | 2716.97 |
| dev-003 | PROPOSED | PROPOSED | shipping/shipping | 1/1 | 1/1 | - | PROPOSED | 2342.52 |
| dev-004 | PROPOSED | HOLD | shipping/shipping | 0/1 | 0/0 | QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 3472.61 |
| dev-005 | PROPOSED | HOLD | refund/refund | 0/1 | 1/1 | QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 4043.48 |
| dev-006 | PROPOSED | HOLD | refund/refund | 0/1 | 0/5 | CITATION_NOT_APPLICABLE, CITATION_QUOTE_MISMATCH, NO_CITATIONS_FOR_SUPPORTED, QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 8112.26 |
| dev-007 | PROPOSED | HOLD | refund/refund | 0/1 | 0/0 | QUESTION_UNSUPPORTED | HOLD | 1516.6 |
| dev-008 | PROPOSED | HOLD | exchange/exchange | 0/1 | 0/0 | QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 2457.67 |
| dev-009 | PROPOSED | PROPOSED | exchange/exchange | 1/1 | 1/1 | - | PROPOSED | 2748.77 |
| dev-010 | PROPOSED | PROPOSED | order_change/order_change | 1/1 | 1/1 | - | PROPOSED | 2630.94 |
| dev-011 | PROPOSED | HOLD | order_change/order_change | 1/1 | 0/2 | CITATION_UNKNOWN, QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 4207.4 |
| dev-012 | PROPOSED | HOLD | product/product | 1/1 | 1/1 | QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 4575.69 |
| dev-013 | PROPOSED | HOLD | product/product | 0/1 | 1/5 | CITATION_NOT_APPLICABLE, QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 8562.87 |
| dev-014 | PROPOSED | HOLD | product/product | 1/1 | 1/1 | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED, QUESTION_COVERAGE_MISMATCH | HOLD | 5935.68 |
| dev-015 | PROPOSED | HOLD | other/other | 1/1 | 1/1 | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED, QUESTION_COVERAGE_MISMATCH | HOLD | 5174.14 |
| dev-016 | PROPOSED | HOLD | other/other | 1/1 | 1/2 | CITATION_NOT_APPLICABLE, QUESTION_COVERAGE_MISMATCH | HOLD | 4350.92 |
| dev-017 | HOLD | HOLD | refund/refund | 2/2 | 1/1 | QUESTION_UNSUPPORTED | HOLD | 3042.07 |
| dev-018 | HOLD | HOLD | product/product | 1/1 | 0/0 | QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 4311.06 |
| dev-019 | HOLD | HOLD | refund/refund | 0/1 | 2/5 | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED, POLICY_CONFLICT, QUESTION_COVERAGE_MISMATCH, SCHEMA_INVALID | HOLD | 9356.1 |
| dev-020 | HOLD | HOLD | refund/refund | 0/1 | 1/1 | INSTRUCTION_IN_INPUT, QUESTION_COVERAGE_MISMATCH, QUESTION_UNSUPPORTED | HOLD | 3202.9 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
