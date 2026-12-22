# P10.1 작업

- [x] 새 합성 개발 5건·LF SHA·중복/검색 검사와 v2 진단/중단 조건을 모델 결과 전에 잠근다. (`da3f33d`, `fixtures/datasets_p101/manifest.json`)
- [x] 기본 off 구성요소 관계 allowlist를 구현하고 결정론적·HTTP 안전 반례를 검증한다. (`python -m pytest -q tests/test_p10_composition_diagnostics.py tests/test_p10_run_audit.py tests/test_p814_composition_gate.py tests/test_p816_quote_draft.py`: 10 passed)
- [x] 실제 로컬 모델 제품 5건×3회·원시 감사로 명령 누락과 독립 상태/게이트 결함을 분리한다. (`python -m scripts.audit_p101_runs evidence/runs/p101-diagnostic-1 evidence/runs/p101-diagnostic-2 evidence/runs/p101-diagnostic-3 --git-sha da3f33d2f8164ad66c1c5e03fb6a3075773156c5 --output evidence/p101-audit.json`; [증거](../../../evidence/p101-component-relations.md); P10의 category 불일치는 별도 재현 필요)
- [x] A/B/C 교차 판정, P11 시작 조건, 한계, 인수 문서와 원격 OpenSpec strict CI를 기록한다. ([인터뷰 원장](../../../docs/INTERVIEW_LEDGER.md), [증거](../../../evidence/p101-component-relations.md), [Actions 51029683168](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51029683168) 성공; P11 시작 조건 미충족)
