# P12.0.1 작업

- [x] 계약 밖 판정을 조기 반환(모델 오류·비dict·pydantic 무효) 전에 계산해 모든 반환 경로에 적용하고 flag off 무변경을 유지한다. (`python -m pytest tests/test_p1201_gate_order.py -q` 10건 통과)
- [x] 조기 반환 경로의 계약 밖 판정·계약 내 사유 미합성·flag off 회귀를 결정론 단위·HTTP 반례로 고정한다. (`python -m pytest -q` 전체 통과, [감사 반례](../../../tests/test_p1201_audit.py))
- [x] 새 합성 개발 6건·코드·감사기를 결과 전에 잠그고 사전 등록을 기록한다. ([사전 등록](../../../evidence/p1201-preregistration.md), `python scripts/validate_p1201_dataset.py` 판정 확정)
- [x] 기준선·후보 각 3회의 실제 모델 짝 run과 기계 감사로 관문(잠금·안전·기준선 순수·계약 판정 100%)을 판정한다. ([감사](../../../evidence/p1201-audit.json), [판정](../../../evidence/p1201-gate-order-evaluation.md); 전 관문 통과·기본 off)
- [x] 결과·기본값·P12.1 조건을 원장·인수 문서·CI에 기록한다. ([원장](../../../docs/INTERVIEW_LEDGER.md), [인수](../../../docs/HANDOFF.md), [Actions 52104260458](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52104260458): Python·Compose·OpenSpec strict 성공)
