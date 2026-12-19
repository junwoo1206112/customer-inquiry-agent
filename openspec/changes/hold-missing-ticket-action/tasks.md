# Tasks: Missing ticket action gate

- [x] 기존 게이트의 PASS+`ticket_action: null`을 재현하고 기준 결과를 기록한다. (`evidence/q1-proposal-integrity.md`: `BEFORE PASS []`)
- [x] `NO_TICKET_ACTION` 제안 단계 HOLD를 구현하고 정상·미지원 제안을 보존한다. (`app/gate.py`, `tests/test_intake_gate.py`)
- [x] 게이트 단위 및 실제 API 경계에서 HOLD 승인·실행 차단, POST 0을 검증한다. (`python -m pytest -q tests/test_intake_gate.py tests/test_review_approval.py`, `evidence/q1-proposal-integrity.md`)
- [x] 전체 테스트·Ruff·기존 계약 평가와 원본/새 OpenSpec strict를 실행한다. (모두 통과, `evidence/q1-proposal-integrity.md`, `evidence/runs/20261219T_q1_contract/`)
- [x] 실제 Ollama 개발셋 관찰을 별도 run에 기록하고 결과를 공개 이력과 구분한다. 기존 holdout은 재평가하지 않는다. (`evidence/runs/20261219T_q1_local_model_dev/`, 20건)
- [x] 실제 모델 보고서의 티켓 성공률이 요약 JSON과 일치하도록 렌더러를 수정하고 분모 0·양수 사례를 검증한다. 기존 run은 수정하지 않는다. (`tests/test_evaluation.py::test_local_report_displays_ticket_success_rate_from_summary`, 2건 통과)
- [x] CI의 OpenSpec 검증기를 두 변경 모두 strict 검증하도록 확장하고 실제 원격 run 성공을 확인한다. (커밋 `e40f67860f3873f247485315c9c790ec0b0f9e38`, Actions run `50509023374`, Python·strict 성공)
- [x] `README.md`, `docs/HANDOFF.md`, `docs/INTERVIEW_LEDGER.md`에 변경 이유·영향·검증 수치·남은 모델 품질 문제를 기록한다. (`evidence/q1-proposal-integrity.md`)

완료 기준: 모델의 누락 명령을 생성하지 않고 새 제안에서 `NO_TICKET_ACTION` HOLD, 승인·POST 0을 재현 가능하게 확인. 새 모델 성공률 달성 주장은 이 변경의 완료 조건이 아니다.
