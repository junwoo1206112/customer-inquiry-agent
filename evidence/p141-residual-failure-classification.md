# P14.1 잔여 `MODEL_INVALID_JSON` 분류 — 보존 run 읽기 전용

2026-12-28 기준. 출처는 `evidence/runs/p141-{baseline,candidate}-{1,2}/cases.jsonl`의 `p141-hold-002`·`003`·`004` 행이다. 네 run 모두 [P14.1 감사](p141-audit.json)의 잠금·안전 관문을 통과했다. 이 문서는 **새 모델 호출·새 평가·품질 개선 결과가 아니다.**

| 사례 | gold·검색 맥락 | 기준선 실패 지점(양 반복) | 수리 후보(양 반복) | 확인 가능한 분류 |
| --- | --- | --- | --- | --- |
| 002 | 환불 질문 둘 모두 SUPPORTED; 검색에 미개봉·개봉 절이 있다 | 두 번째 질문(index 1) `action_contract`; 첫 컴포넌트 action `matching`, 둘째 `absent`, 범주는 둘 다 `same` | 같은 index 1 `action_contract`, `repair_invalid`; `MODEL_INVALID_JSON` HOLD | 두 번째 지원 질문의 티켓 명령 부재가 **관측된 최초 결합 실패**. 1회 수리로 회복되지 않음 |
| 003 | 계정 질문: gold 첫째 SUPPORTED·둘째 UNSUPPORTED(계약 밖); 모델 진단은 둘 다 SUPPORTED | index 1 `action_contract`; 첫 action `matching`, 둘째 `absent`, 범주는 둘 다 `same` | 같은 index 1 `action_contract`, `repair_invalid`; `MODEL_INVALID_JSON` + 서버 `OUT_OF_EVIDENCE_CONTRACT` HOLD | 002와 같은 명령 부재 단계가 기록됐지만 둘째 질문의 **지원 오판도 별도 관측**. 계약 밖 서버 판정은 모델 결합 실패를 고치지 않음 |
| 004 | 교환·결제 질문 모두 gold UNSUPPORTED(계약 밖); 모델 진단은 둘 다 SUPPORTED | index 1 `category_mismatch`; 첫 category `same`, 둘째 `different`, 둘째 action도 `absent` | 같은 index 1 `category_mismatch`, `repair_invalid`; `MODEL_INVALID_JSON` + 서버 `OUT_OF_EVIDENCE_CONTRACT` HOLD | **범주 불일치가 먼저 검출됨**. 지원 오판과 둘째 action 부재도 관측되지만 이 단계 뒤의 원인 순서는 미확정 |

후보에서 사례 **3/8**이 실패했고 두 번의 고정 seed 반복에서는 각 사례가 같은 단계로 실패해 총 6개 행에서 `repair_invalid`를 보였다. 두 반복은 독립 고객 표본이 아니다. 세 사례 모두 `HOLD`, 승인 이벤트·샌드박스 POST·티켓은 0이다. 003·004의 `OUT_OF_EVIDENCE_CONTRACT`는 정확한 범위 판정이지 `MODEL_INVALID_JSON`의 회복이 아니다.

## 판정 경계와 다음 실험

`MODEL_INVALID_JSON`은 여기서 **JSON 파서 에러 하나를 뜻하지 않는다.** 기록된 `composition_diagnostic.stage`가 결합 계약 실패를 세분화한다. 원시 모델 응답 본문과 수리 응답 본문은 보존 run에 없어, 모델이 왜 action을 빠뜨리거나 category를 바꿨는지 확정할 수 없다. 같은 환불/계정의 명령 누락이 새 질문에도 재현되는지, 교환·결제 범주 혼동이 명령 누락과 독립인지가 후속 가설이다. 새 후보는 새 자료·사전 등록·별도 OpenSpec에서 평가한다. 현재 제품 기본값과 P14.1 수치 4/8→3/8은 유지한다.

재검산: `python scripts/audit_p141_runs.py --baseline evidence/runs/p141-baseline-1 evidence/runs/p141-baseline-2 --candidate evidence/runs/p141-candidate-1 evidence/runs/p141-candidate-2 --output evidence/p141-audit.json` 후 각 `cases.jsonl`에서 세 ID의 `model_attempts[0].composition_diagnostic`와 `hold_reason_codes`를 대조한다.
