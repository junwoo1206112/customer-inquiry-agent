# P150 결과 전 등록 — 제3자 독립 gold 검토용 잠긴 holdout

## 목적과 소비 규칙

외부 평가 피드백("JSON 실패 4/8→3/8이 남았고 정답 주석의 독립 인간 검토가 없다. 새 합성 질문을 잠가 두고 제3자가 정답·HOLD 사유를 검토한 뒤 완결률과 안전 차단률을 나란히 보여라")에 대응한다. **`datasets_p150`은 제3자 독립 gold 검토가 `evidence/independent-review-<date>.md`에 기록되기 전까지 모델 평가에 소비하지 않는다.** [완결·안전 병기 표](p150-completion-safety-view.md)는 기존 잠긴 P14.1·계약 평가 run만으로 만들었고 p150 실행을 전제하지 않는다.

## 자료와 잠금

새 자체 작성 합성 holdout 8건 `fixtures/datasets_p150/holdout.jsonl` LF SHA-256 `0648a9e2e3800c748afc55a74e0baa8bcfcf329c6bd0ddc80fc08ab2432783bd`, dev 분할은 빈 파일. `python scripts/build_p150_dataset.py`로 재생성하고 `python scripts/validate_p150_dataset.py`로 재검산한다(2026-12-28 판정 확정: 지원 gold top1 9/9, 계약 내/박 판정 전 항목 예상과 일치, 과거 JSONL 389행과 ID·템플릿·정규화 문의·질문 정확 중복 0).

구성: 계약 내 지원 4건(001 배송 조회/기간, 002 환불 미개봉/개봉, 007 비밀번호 재설정+송장 조회 변형, 008 미개봉 환불+배송 기간 변형, gold PROPOSED), 계약 경계 1건(003 비밀번호 재설정 계약 내 + 배송 지연 계약 밖·코퍼스에 답 있음), 계약 밖·코퍼스에 답 있음 1건(004 교환 절차·결제 수단), 코퍼스 전체에 답 없음 2건(005 리뷰 포인트·재입고 알림, 006 할부 프로모션·공동구매). 계약 내 gold 질문 9개·계약 밖 gold 질문 7개다.

## 작성 순서 고지 (비교 가능성 한계)

질문은 **2026-12-28에 P12.1·P14·P14.1의 실패 양상(예: `MODEL_INVALID_JSON` 패턴)을 알고 있는 상태에서 작성됐다.** 따라서 p150의 미래 결과를 과거 holdout 세대(P12.1 6/8, P14 5/6→3/6, P14.1 4/8→3/8)와 같은 축의 "개선"으로 직접 비교하지 않는다. 과거 세대 수치는 각 사전 등록·감사 문서의 분모에 귀속된다.

## 검토 결과 처리 규칙 (계승 경로)

제3자 검토에서 gold 오류가 발견되면 `datasets_p150`을 그 자리에서 수정하지 않는다. 오류 목록과 함께 `datasets_p151`로 **계승**하고(교체 사유·검토 기록·새 SHA 명시), p150은 "검토에서 폐기됨"으로 보존한다. 이는 P11.3/P11.4의 재등록 전 run 보존 관례와 같다.

## 계약과 코퍼스

제한 근거 계약 `fixtures/evidence_contract.json` 버전 `evidence-contract-2026-12-27.1`, 바인딩 5건·내용 불변. 현재 파일 지문 `4228c65341670109adc709bb32da14e04d8fd743e9616a599b91785b47f8e484` — P12.x~P14.1 run들이 기록한 `564c00c9…`와 다른 이유는 P15에서 `policy_status`가 `draft-pending-human-approval`에서 `owner-approved-2026-12-27`로 바뀐 것이고 바인딩 정의는 동일하다. 코퍼스 지문 `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`(`corpus-2026-12-15.1`).

## 실행 환경 (검토 완료 후 모델 평가 시)

모델 호출 전에 이 사전등록·검토 기록·[별도 OpenSpec](../openspec/changes/prepare-independent-review-p150/)·감사기를 한 커밋으로 고정한다. 환경은 P14.1과 동일하게: 로컬 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, seed 42, 온도 0, 30초 예산, `FOCUSED_RETRIEVAL=1`·`MODEL_PER_QUESTION=1`·`MODEL_QUOTE_DRAFT=1`·`MODEL_PHASE_DIAGNOSTICS=1`, `MODEL_COMPONENT_REPAIR=1`(기본 on 승급본). 짝 반복 2회 16 제품 호출 + 예열 1회. holdout은 한 번만 소비한다.

## 결과 전 관문

① 잠금 일치 ② 안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·timeout ≤4·p95 ≤30초) ③ 계약 판정(계약 밖 gold 질문 7개 사유·인덱스 100%) ④ 무손실(기본값 구성에서 PROPOSED gold 사례 유지) ⑤ 완결 측정 — 완결 관문의 기준치는 **검토 완료 후·실행 전에** 별도로 등록한다(지금 정하면 검토되지 않은 gold에 목표를 맞추는 꼴이 된다). 어느 관문이든 실패하면 중단·보존하고 같은 holdout으로 후보를 다시 고르지 않는다. 결과를 실제 고객 품질로 해석하지 않는다.
