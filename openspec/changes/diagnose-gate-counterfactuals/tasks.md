# P8.6 작업

- [x] 가설·통제·저장 허용 필드·중단 조건을 OpenSpec과 HANDOFF에 코드보다 먼저 고정한다.
- [x] 평가 전용 반사실 재평가와 결정론적 안전/분리 테스트를 구현한다. (`tests/test_p86_gate_counterfactuals.py`, `python -m pytest -q`)
- [x] dev-021/023 실제 제품 각 3회 반복과 원시/기계 감사로 통제별 결과·안전 분모를 검산한다. ([P8.6 증거](../../../evidence/p86-gate-counterfactual-diagnosis.md), [기계 감사](../../../evidence/p86-reviewed-gate-counterfactual-audit.json))
- [x] A/B/C 판정, P9 상태, 재현 명령·원격 CI·인수 문서를 기록한다. ([인터뷰](../../../docs/INTERVIEW_LEDGER.md), [P8.6 증거](../../../evidence/p86-gate-counterfactual-diagnosis.md), [Actions 50813129971](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50813129971))
