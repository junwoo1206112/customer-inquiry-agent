# Tasks: P5 focused question retrieval

- [x] P3 공개 run·검색셋을 개발 진단으로 분해하고 A/B/C 교차검토, 단일 후보와 사전 승급 기준을 기록한다. (`docs/INTERVIEW_LEDGER.md`, `evidence/p5-preregistration.md`)
- [x] 새 합성 holdout과 질문별 정답·중복/누출 검사·LF SHA를 결과 보기 전에 잠근다. (`python scripts/validate_p5_dataset.py`, holdout SHA `008633b7…`, 커밋 `df1a81e`)
- [x] 기본 off 질문별 top 1 후보와 검색 snapshot/manifest를 구현하고 안전·fallback 계약 테스트를 통과한다. (`python -m pytest -q`, `python -m ruff check app scripts tests` 통과)
- [x] 같은 커밋·모델 조건에서 실제 로컬 모델 off/on 각 1회 실행하고 검색 노출·인용·성공·안전·지연을 검산한다. (`python scripts/compare_p5_runs.py evidence/runs/p5-baseline-holdout evidence/runs/p5-candidate-holdout --output evidence/p5-paired-comparison.json`, `evidence/p5-focused-retrieval-evaluation.md`)
- [x] 승급 여부와 실패 사례·한계를 README·HANDOFF·원장·증거에 기록하고 원격 CI를 확인한다. (승급 실패·기본 off, [Actions run 50626478740](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50626478740) 성공)

체크박스는 실행 명령·결과·코드 SHA·해당 CI 근거가 생겼을 때만 완료한다.
