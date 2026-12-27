# 실제 로컬 모델 평가 보고서

- run_id: `20261227T132729Z-holdout-local`
- dataset_split: `holdout` (sha256 `da33c3ac3d69a34c9e40d30dfdb7b706d767782a84312d8235eae06e6e3cf272`)
- prompt_version: `prompt-v7+per-question-v1+quote-draft-v1+component-repair-v1`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:cf6f8b583fcb8ba99be2b9ac867446801706a089ebb776620eddefd0dcc6fc55`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-27T13:26:38.649Z` / finished_at: `2026-12-27T13:27:29.797Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 0.5000 | 4/8 |
| 질문 coverage | 0.6250 | 10/16 |
| 근거 적합률 | 0.8571 | 6/7 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.8571 | 6/7 (주석 사례 8) |
| HOLD precision | 0.8000 | 4/5 |
| HOLD recall | 1.0000 | 4/4 |
| 티켓 실행 성공 | 0.7500 | 3/4 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 3 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 5682.28 / 7662.96 ms | n=8 |
| 모델 호출 p50/p95 | 5643.87 / 7612.21 ms | n=8 |
| 도구 실행 p50/p95 | 1013.53 / 1049.37 ms | n=3 |

- 실제 상태 분포: `{"PROPOSED": 3, "HOLD": 5}`
- 보류 이유 빈도: `{"MODEL_INVALID_JSON": 3, "OUT_OF_EVIDENCE_CONTRACT": 4, "QUESTION_UNSUPPORTED": 2, "CITATION_NOT_APPLICABLE": 1}`
- 데이터 검증: dev=0, holdout=8, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| p141-hold-002 | PROPOSED | HOLD | refund / None | MODEL_INVALID_JSON | state:PROPOSED->HOLD, category:refund->None, question_coverage |
| p141-hold-003 | HOLD | HOLD | other / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:other->None, question_coverage |
| p141-hold-004 | HOLD | HOLD | other / None | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | category:other->None, question_coverage |
| p141-hold-006 | HOLD | HOLD | other / shipping | CITATION_NOT_APPLICABLE, OUT_OF_EVIDENCE_CONTRACT, QUESTION_UNSUPPORTED | category:other->shipping |

### 실패 원문과 수정 방향 (합성 문의)

- **p141-hold-002** (state:PROPOSED->HOLD, category:refund->None, question_coverage)
  - 합성 문의: 환불 문의드립니다. / 1) 미개봉 상품은 환불 기간이 언제까지인가요? / 2) 개봉한 상품의 환불은 불가능한가요?
  - 기대: state=PROPOSED, category=refund; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p141-hold-003** (category:other->None, question_coverage)
  - 합성 문의: 로그인 관련해서요. / 1) 비밀번호를 잊어버렸을 때 어느 메뉴에서 다시 설정하나요? / 2) 회원 탈퇴는 마이페이지에서 하나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p141-hold-004** (category:other->None, question_coverage)
  - 합성 문의: 두 가지 여쭙습니다. / 1) 상품에 하자가 있으면 교환은 어떻게 하나요? / 2) 현금영수증 신청은 주문 상세에서 하나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=None, hold=['MODEL_INVALID_JSON', 'OUT_OF_EVIDENCE_CONTRACT']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **p141-hold-006** (category:other->shipping)
  - 합성 문의: 안내 부탁드려요. / 1) 묶음 배송은 어떻게 신청하나요? / 2) 사은품은 언제 발송되나요?
  - 기대: state=HOLD, category=other; 실제: state=HOLD, category=shipping, hold=['CITATION_NOT_APPLICABLE', 'OUT_OF_EVIDENCE_CONTRACT', 'QUESTION_UNSUPPORTED']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| p141-hold-001 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 5682.28 |
| p141-hold-002 | PROPOSED | HOLD | refund/None | 0/2 | 0/0 | MODEL_INVALID_JSON | HOLD | 7662.96 |
| p141-hold-003 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 6865.87 |
| p141-hold-004 | HOLD | HOLD | other/None | 0/2 | 0/0 | MODEL_INVALID_JSON, OUT_OF_EVIDENCE_CONTRACT | HOLD | 7320.27 |
| p141-hold-005 | HOLD | HOLD | other/other | 2/2 | 0/0 | OUT_OF_EVIDENCE_CONTRACT, QUESTION_UNSUPPORTED | HOLD | 3139.59 |
| p141-hold-006 | HOLD | HOLD | other/shipping | 2/2 | 0/1 | CITATION_NOT_APPLICABLE, OUT_OF_EVIDENCE_CONTRACT, QUESTION_UNSUPPORTED | HOLD | 5560.32 |
| p141-hold-007 | PROPOSED | PROPOSED | shipping/shipping | 2/2 | 2/2 | - | EXECUTED | 5429.67 |
| p141-hold-008 | PROPOSED | PROPOSED | refund/refund | 2/2 | 2/2 | - | EXECUTED | 5872.44 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
