# P10.2 작업

- [x] 새 합성 통제 개발 7건·LF SHA·중복/검색·질문별 gold·중단 조건을 모델 결과 전에 고정한다. (`8844a91`, `fixtures/datasets_p102/manifest.json`; purpose 표시 교정 `ef13b3d` 뒤 공식 재실행, [예비 제외](../../../evidence/p102-preflight-exclusion.md))
- [x] 결정론적 결합·HTTP 안전 반례와 원시 감사의 허용 목록·gold/안전 변조 거부를 검증한다. (`python -m pytest -q tests/test_p10_composition_diagnostics.py tests/test_p102_run_audit.py`: 8 passed)
- [x] 실제 로컬 모델 제품 7건×3회·동일 provenance 감사로 지원 상태/명령/범주/게이트 실패를 분리한다. (`python -m scripts.audit_p102_runs evidence/runs/p102-diagnostic-1 evidence/runs/p102-diagnostic-2 evidence/runs/p102-diagnostic-3 --git-sha ef13b3da54e25fb3bec0aa32a76f896c1b4d8922 --output evidence/p102-audit.json`; [증거](../../../evidence/p102-controlled-diagnosis.md))
- [x] A/B/C 교차 판정·P11 단일 후보 진입 여부·한계·README/HANDOFF·원격 OpenSpec strict CI를 기록한다. ([인터뷰 원장](../../../docs/INTERVIEW_LEDGER.md), [공식 증거](../../../evidence/p102-controlled-diagnosis.md), [교정 Actions 51087873268](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51087873268) 성공; P11 전체 단일 후보 시작 조건 미충족)
