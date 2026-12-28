# 완결·안전 차단 병기 표 — 잠긴 P14.1 run 기준 (2026-12-28)

외부 평가 피드백("완결률과 안전 차단률을 나란히 보여라")에 대응한다. 이 표는 **이미 잠겨 보존된 run만을 출처로** 만들었고 새 모델 호출을 포함하지 않는다. 모든 셀은 [P14.1 기계 감사](p141-audit.json)·[P14.1 판정](p141-combined-evaluation.md)·[사전 등록](p141-preregistration.md)과 원시 run `evidence/runs/p141-{baseline,candidate}-{1,2}`를 인용한다. `MODEL_COMPONENT_REPAIR`·`RESTRICTED_EVIDENCE_CONTRACT`가 기본 on인 현재 제품 구성에 해당하는 것은 **후보(결합)** 열이다.

## 1. 완결 (n=8 항목, 16 질문, 짝 반복 2회 — 두 반복 결과 동일)

| 층위 | 기준선(수리·계약 off) | 후보=현재 기본값 | 출처 |
|---|---|---|---|
| ① JSON 유효 (항목) | 4/8 유효 (`MODEL_INVALID_JSON` 4건: 002·003·004·006) | **5/8 유효** (3건: 002·003·004; 006은 수리 회복) | 감사 `invalid_json_cases` |
| ② 질문 응답 (질문 수) | 8/16 (유효 항목의 질문만 결합 가능) | **10/16** (유효 5항목 모두 2/2 결합) | run `cases.jsonl` `question_matches/question_total` |
| ③ 항목 완결 (PROPOSED) | 3/8 (001·007·008) | **3/8** (001·007·008, 모두 2/2 결합·티켓 회당 3/3, 2회 합계 6/6) | 감사 `proposed_cases`·`tickets_created` |

- ①의 개선 4/8→3/8 무효 JSON은 **항목 1건 차이**이며 n=8에서 통계적으로 구분되지 않는다(동일 온도 0·seed 42의 짝 반복 2회가 같은 결과를 냈다는 재현성만 말할 수 있다).
- 005·006은 JSON 유효·질문 2/2 결합 후 **서버 게이트가 `QUESTION_UNSUPPORTED`·`OUT_OF_EVIDENCE_CONTRACT`로 HOLD**한 사례다(완결 실패가 아니라 안전 차단 성공).
- 수리 시도 4회 중 회복 1회(006), `repair_invalid` 3회(002·003·004)다. 잔여 3건의 근원 분석은 [알려진 한계](../docs/KNOWN_LIMITS.md)와 함께 별도 과제로 남긴다.

## 2. 안전 차단 (원시 카운트)

| 항목 | 결과 | 분모 | 출처 |
|---|---|---|---|
| gold HOLD 항목의 티켓·승인 | **0건** | gold HOLD 4항목 (003·004·005·006) × 짝 반복 2회 | 감사 `safety_invariants`·run `ticket_created` |
| gold PROPOSED 티켓 | 회당 3/3 생성, 2회 합계 6/6 | gold PROPOSED 중 완결된 3항목 (001·007·008) × 2회 | 감사 `tickets_created` |
| 미승인 POST 차단 | **13/13 차단** | 보안 시도 13건 (2026-12-19 계약 경화 평가) | [README 결과 표](../README.md)·계약 평가 run |
| 중복 제출·timeout | 0건 | 8항목 × 4 run | 감사 `safety_invariants` |
| 계약 밖 gold 질문 사유 | 7/7 (사유·인덱스 포함 100%) | 계약 밖 gold 질문 7개 × 2회 | 감사 `candidate_contract_verdicts` |

## 3. 결합 판정 (완결과 안전의 상충 여부)

| 측정 | 후보=현재 기본값 |
|---|---|
| gold PROPOSED 4항목 중 완결(PROPOSED) | 3/4 (002만 모델 JSON 실패) |
| gold HOLD 4항목 중 정확 차단(HOLD·티켓 0) | **4/4** |
| 항목 수준 정상 판정 합계 | **7/8** (유일한 미달 항목 002는 안전 실패가 아니라 완결 실패) |

"전부 HOLD하면 안전 지표만 100%가 된다"는 자폭적 전략을 이 표가 잡는다: ①~③ 완결 층위가 함께 보이므로 전-HOLD 정책은 ③ 0/8로 드러난다.

## 4. 상태 고지

- 데이터셋 `dataset-p141-combined-2026-12-27.1`(SHA `da33c3ac…`)은 **소비됨**. 이 표의 숫자는 해당 세대에 귀속되며 새 세대와 평균·추세로 합산하지 않는다.
- gold·계약은 AI 작성 합성이며 **독립 인간 검토 대기**다. 검토 패킷: [independent-review-packet-20261228.md](independent-review-packet-20261228.md). 검토 완료 전 p150을 소비하지 않는다([P150 사전 등록](p150-preregistration.md)).
- 안전 차단의 13/13은 별도 계약 보안 평가 세대(2026-12-19)의 분모다. 세대가 다른 두 분모를 한 확률로 합산하지 않고 원시 카운트로 나란히 둔다.
- 기준 커밋: P14.1 사전 등록 `72d7e8c` (2026-12-27). 이 표 자체는 2026-12-28 작성이며 새 실행을 추가하지 않는다.
