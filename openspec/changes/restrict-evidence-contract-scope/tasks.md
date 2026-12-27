# P12.0 작업

- [x] 계약 파일 초안, 로더·검증기, 게이트 사유 3종, 조건부 승인 결속, manifest 기록을 OpenSpec 설계에 맞춰 구현한다. (`python -m pytest tests/test_p120_contract_gate.py -q` 11건 통과)
- [x] 계약 반례(계약 밖 SUPPORTED, 계약 내 모델 미지원, 미등록 근거 인용, 승인 뒤 계약 변경, flag off 무변경)를 결정론 단위·HTTP 테스트로 고정한다. (`python -m pytest -q` 전체 통과)
- [x] 새 합성 개발 6건과 계약 파일·코드를 결과 전에 잠그고 사전 등록을 기록한다. ([사전 등록](../../../evidence/p120-preregistration.md), `python scripts/validate_p120_dataset.py` 판정 확정)
- [x] 기준선·후보 각 3회의 실제 모델 짝 run과 기계 감사로 사전 등록 관문(안전·계약 판정·승인 결속)을 판정한다. ([감사](../../../evidence/p120-audit.json), [판정](../../../evidence/p120-restricted-evidence-evaluation.md); 잠금·안전·기준선 통과, 계약 판정 관문 실패·기본 off)
- [x] 정책 미결정 항목을 인터뷰 원장에 유지하고 결과·기본값·P12.1 보류와 인수 문서·원격 CI를 기록한다. ([원장](../../../docs/INTERVIEW_LEDGER.md), [인수](../../../docs/HANDOFF.md), [Actions 52102592509](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52102592509): Python·Compose·OpenSpec strict 성공)
