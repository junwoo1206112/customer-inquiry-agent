# Tasks: P6 structured output

- [x] A/B/C가 P5 실패·Ollama 계약·안전·데이터 독립성을 검토하고 후보·승급 기준을 사전 등록한다. (`docs/INTERVIEW_LEDGER.md`, `evidence/p6-preregistration.md`)
- [x] 새 합성 holdout 20건의 질문별 정답·과거 자료 충돌/유사도·LF SHA를 모델 실행 전에 잠근다. (`python scripts/validate_p6_dataset.py`, holdout SHA `4de2f064…`, 고정 커밋 `45dbae9`)
- [x] 기본 off 단일 질문 schema 후보와 모드/해시 증거를 구현하고 기존 게이트·fallback 계약 테스트를 통과한다. (`python -m pytest -q`, Ruff 통과)
- [x] 고정 커밋·모델 조건에서 실제 로컬 모델 off/on 각 1회, 안전·성공·인용·지연·타임아웃 짝 검산을 완료한다. (`python scripts/compare_p6_runs.py evidence/runs/p6-baseline-holdout evidence/runs/p6-candidate-holdout --output evidence/p6-paired-comparison.json`, `evidence/p6-structured-output-evaluation.md`)
- [x] 승급 여부·실패 사례·한계를 증거·README·HANDOFF·원장에 남기고 원격 CI를 확인한다. (승급 실패·기본 off, [Actions run 50630103336](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50630103336) 성공)

체크는 재현 가능한 명령·결과·코드 SHA·CI 근거 후에만 완료한다.
