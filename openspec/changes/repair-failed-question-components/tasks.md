# P14 작업

- [x] 컴포넌트 수리 재시도(단계별 고정 교정 문구·전체 교체·재결합 검증·예산/digest 경계)를 구현하고 flag off 무변경을 유지한다. (`python -m pytest tests/test_p14_repair.py -q` 12건 통과)
- [x] 수리 반례(내부 파싱 실패 회복/재실패, 결합 단계별 수리, 재결합 실패, digest 불일치, flag off 회귀, 승인 경계)를 결정론 테스트로 고정한다. (`python -m pytest -q` 전체 통과, [감사 반례](../../../tests/test_p140_audit.py) 6건)
- [x] 새 합성 개발 6건·감사기를 결과 전에 잠그고 사전 등록을 기록한다. ([사전 등록](../../../evidence/p140-preregistration.md), `python scripts/validate_p140_dataset.py` 판정 확정)
- [x] 기준선·후보 각 3회의 실제 모델 짝 run과 기계 감사로 관문(잠금·안전·무손실·완결 순감소)을 판정한다. ([감사](../../../evidence/p140-audit.json), [판정](../../../evidence/p140-repair-evaluation.md); 전 관문 통과·기본 off)
- [x] 결과·기본값·다음 조건을 원장·인수 문서·CI에 기록한다. ([원장](../../../docs/INTERVIEW_LEDGER.md), [인수](../../../docs/HANDOFF.md))
