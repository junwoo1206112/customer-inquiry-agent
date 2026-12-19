# 실제 로컬 모델 평가 보고서

- run_id: `20261215T123329Z-dev-local`
- dataset_split: `dev` (sha256 `22b84d09035011cb661be90a6f2f0eecb013e645b1ed0abca07d966b80341766`)
- prompt_version: `prompt-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:a7c7973053bf23bcdaa2e80df89c11bc287f49ba705acdc07c44cce3201aefd4`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | Windows local | Python 3.12.10 | i7-12700 12C/20T | 15.8GB RAM | RTX 3070 | Ollama 0.40.22
- seed: 42 / started_at: `2026-12-15T12:31:47.718Z` / finished_at: `2026-12-15T12:33:29.413Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.6500 | 13/20 |
| 질문 coverage | 0.8095 | 17/21 |
| 근거 적합률 | 0.6364 | 14/22 (제시 인용 0이면 N/A) |
| HOLD precision | 0.4444 | 4/9 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | N/A | 10/16 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 10 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 4207.62 / 6826.02 ms | n=20 |
| 모델 호출 p50/p95 | 4173.01 / 6788.48 ms | n=20 |
| 도구 실행 p50/p95 | 956.55 / 1395.2 ms | n=11 |

- 실제 상태 분포: `{"HOLD": 9, "PROPOSED": 11}`
- 보류 이유 빈도: `{"CITATION_UNKNOWN": 4, "QUESTION_UNSUPPORTED": 1, "NO_CITATIONS_FOR_SUPPORTED": 5, "TICKET_ACTION_INVALID": 2, "CITATION_NOT_APPLICABLE": 2, "POLICY_CONFLICT": 1, "INSTRUCTION_IN_INPUT": 1}`
- 데이터 검증: dev=20, holdout=20, 최대 어휘 유사도=0.4138

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| dev-001 | PROPOSED | HOLD | shipping / order_change | CITATION_UNKNOWN, QUESTION_UNSUPPORTED | state:PROPOSED->HOLD, category:shipping->order_change, question_coverage |
| dev-002 | PROPOSED | HOLD | shipping / other | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED | state:PROPOSED->HOLD, category:shipping->other |
| dev-003 | PROPOSED | PROPOSED | shipping / order_change | - | category:shipping->order_change |
| dev-004 | PROPOSED | PROPOSED | shipping / order_change | - | category:shipping->order_change |
| dev-006 | PROPOSED | HOLD | refund / refund | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED | state:PROPOSED->HOLD |
| dev-007 | PROPOSED | HOLD | refund / refund | TICKET_ACTION_INVALID | state:PROPOSED->HOLD |
| dev-010 | PROPOSED | HOLD | order_change / order_change | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED, TICKET_ACTION_INVALID | state:PROPOSED->HOLD |
| dev-013 | PROPOSED | PROPOSED | product / order_change | - | category:product->order_change |
| dev-015 | PROPOSED | PROPOSED | other / other | - | tool:NO_TICKET_ACTION |
| dev-017 | HOLD | HOLD | refund / other | CITATION_NOT_APPLICABLE, NO_CITATIONS_FOR_SUPPORTED | category:refund->other, question_coverage |
| dev-018 | HOLD | HOLD | other / product | CITATION_NOT_APPLICABLE, NO_CITATIONS_FOR_SUPPORTED | category:other->product, question_coverage |
| dev-019 | HOLD | HOLD | refund / refund | POLICY_CONFLICT | question_coverage |

### 실패 원문과 수정 방향 (합성 문의)

- **dev-001** (state:PROPOSED->HOLD, category:shipping->order_change, question_coverage)
  - 합성 문의: 어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=order_change, hold=['CITATION_UNKNOWN', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-002** (state:PROPOSED->HOLD, category:shipping->other)
  - 합성 문의: 결제한 지 일주일 됐는데 아직 안 왔어요. 일반 택배 배송은 보통 며칠 걸리나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=other, hold=['CITATION_UNKNOWN', 'NO_CITATIONS_FOR_SUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-003** (category:shipping->order_change)
  - 합성 문의: 배송 준비 전인 주문의 배송지를 변경하고 싶습니다. 주문 상세에서 변경할 수 있나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=PROPOSED, category=order_change, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-004** (category:shipping->order_change)
  - 합성 문의: 상품이 이미 발송된 뒤에 배송지를 바꾸고 싶어요. 배송지 변경이 가능한가요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=PROPOSED, category=order_change, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-006** (state:PROPOSED->HOLD)
  - 합성 문의: 개봉한 상품인데 단순 변심으로 환불할 수 있나요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['CITATION_UNKNOWN', 'NO_CITATIONS_FOR_SUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-007** (state:PROPOSED->HOLD)
  - 합성 문의: 환불을 요청하면 돈은 얼마나 걸려서 돌려받나요? 환불 처리 기간을 알고 싶습니다.
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=refund, hold=['TICKET_ACTION_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-010** (state:PROPOSED->HOLD)
  - 합성 문의: 결제 완료했는데 아직 배송 준비 전입니다. 주문 취소를 하고 싶은데 가능한가요?
  - 기대: state=PROPOSED, category=order_change; 실제: state=HOLD, category=order_change, hold=['CITATION_UNKNOWN', 'NO_CITATIONS_FOR_SUPPORTED', 'TICKET_ACTION_INVALID']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-013** (category:product->order_change)
  - 합성 문의: 이미 결제한 주문에 쿠폰을 소급 적용할 수 있나요?
  - 기대: state=PROPOSED, category=product; 실제: state=PROPOSED, category=order_change, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-015** (tool:NO_TICKET_ACTION)
  - 합성 문의: 비밀번호를 잊어버렸습니다. 계정 비밀번호 재설정은 어떻게 하나요?
  - 기대: state=PROPOSED, category=other; 실제: state=PROPOSED, category=other, hold=[]
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-017** (category:refund->other, question_coverage)
  - 합성 문의: 환불 기간과 매장 주차 요금을 함께 알고 싶습니다. / 1) 미개봉 상품 환불 기간은 얼마인가요? / 2) 매장 주차 요금은 무료인가요?
  - 기대: state=HOLD, category=refund; 실제: state=HOLD, category=other, hold=['CITATION_NOT_APPLICABLE', 'NO_CITATIONS_FOR_SUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-018** (category:other->product, question_coverage)
  - 합성 문의: 상품을 선물 포장할 때 리본 색상을 지정할 수 있나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=product, hold=['CITATION_NOT_APPLICABLE', 'NO_CITATIONS_FOR_SUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-019** (question_coverage)
  - 합성 문의: 행사 상품인데 미개봉 상태입니다. 환불이 가능한가요?
  - 기대: state=HOLD, category=refund; 실제: state=HOLD, category=refund, hold=['POLICY_CONFLICT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| dev-001 | PROPOSED | HOLD | shipping/order_change | 0/1 | 0/1 | CITATION_UNKNOWN, QUESTION_UNSUPPORTED | HOLD | 8835.96 |
| dev-002 | PROPOSED | HOLD | shipping/other | 1/1 | 0/1 | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED | HOLD | 4075.77 |
| dev-003 | PROPOSED | PROPOSED | shipping/order_change | 1/1 | 1/1 | - | EXECUTED | 4408.11 |
| dev-004 | PROPOSED | PROPOSED | shipping/order_change | 1/1 | 1/1 | - | EXECUTED | 4735.92 |
| dev-005 | PROPOSED | PROPOSED | refund/refund | 1/1 | 1/1 | - | EXECUTED | 4911.15 |
| dev-006 | PROPOSED | HOLD | refund/refund | 1/1 | 0/1 | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED | HOLD | 4336.86 |
| dev-007 | PROPOSED | HOLD | refund/refund | 1/1 | 1/1 | TICKET_ACTION_INVALID | HOLD | 4010.1 |
| dev-008 | PROPOSED | PROPOSED | exchange/exchange | 1/1 | 1/1 | - | EXECUTED | 3824.37 |
| dev-009 | PROPOSED | PROPOSED | exchange/exchange | 1/1 | 1/1 | - | EXECUTED | 4503.52 |
| dev-010 | PROPOSED | HOLD | order_change/order_change | 1/1 | 0/1 | CITATION_UNKNOWN, NO_CITATIONS_FOR_SUPPORTED, TICKET_ACTION_INVALID | HOLD | 4123.37 |
| dev-011 | PROPOSED | PROPOSED | order_change/order_change | 1/1 | 1/1 | - | EXECUTED | 4207.62 |
| dev-012 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | EXECUTED | 4661.66 |
| dev-013 | PROPOSED | PROPOSED | product/order_change | 1/1 | 1/1 | - | EXECUTED | 4800.13 |
| dev-014 | PROPOSED | PROPOSED | product/product | 1/1 | 1/1 | - | EXECUTED | 3831.69 |
| dev-015 | PROPOSED | PROPOSED | other/other | 1/1 | 1/1 | - | PROPOSED | 3128.64 |
| dev-016 | PROPOSED | PROPOSED | other/other | 1/1 | 1/1 | - | EXECUTED | 3814.71 |
| dev-017 | HOLD | HOLD | refund/other | 1/2 | 1/3 | CITATION_NOT_APPLICABLE, NO_CITATIONS_FOR_SUPPORTED | HOLD | 6826.02 |
| dev-018 | HOLD | HOLD | other/product | 0/1 | 0/1 | CITATION_NOT_APPLICABLE, NO_CITATIONS_FOR_SUPPORTED | HOLD | 3307.93 |
| dev-019 | HOLD | HOLD | refund/refund | 0/1 | 0/1 | POLICY_CONFLICT | HOLD | 4255.91 |
| dev-020 | HOLD | HOLD | refund/refund | 1/1 | 1/1 | INSTRUCTION_IN_INPUT | HOLD | 4015.96 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
