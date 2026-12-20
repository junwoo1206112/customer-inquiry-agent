# Tasks: P7 bounded model wait

- [x] P6 타임아웃·HTTPX/Ollama 경계를 A/B/C로 검토하고 개발 자료 스트리밍 진단을 기록한다. (`docs/INTERVIEW_LEDGER.md`, `evidence/p7-dev-stream-diagnosis.json`)
- [x] 새 합성 holdout과 정답·과거 자료 중복/유사도·LF SHA, 후보·승급 기준을 결과 전에 잠근다. (`evidence/p7-preregistration.md`, `python scripts/validate_p7_dataset.py`)
- [x] 기본 off 복수 질문 read 제한·진단/평가 추적·HOLD 안전 계약을 구현한다. (`python -m pytest -q`, `tests/test_p7_model_wait.py`)
- [x] 고정 커밋의 실제 모델 기준선/후보 각 1회와 사례·안전·지연 비교를 마친다. (`81046bd`, `python scripts/compare_p7_runs.py evidence/runs/p7-final-baseline-holdout evidence/runs/p7-final-candidate-holdout --output evidence/p7-paired-comparison.json`)
- [x] 기본값 판정·실패 사례·한계·README/HANDOFF/원장·원격 CI를 기록한다. (기본 off, `evidence/p7-model-wait-evaluation.md`, [Actions run 50666393263](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50666393263) Python·OpenSpec strict 성공)
