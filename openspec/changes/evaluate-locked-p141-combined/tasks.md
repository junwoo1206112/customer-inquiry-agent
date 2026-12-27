# P14.1 작업

- [x] 새 합성 holdout 8건·감사기를 결과 전에 잠그고 사전 등록을 기록한다. ([사전 등록](../../../evidence/p141-preregistration.md), `python scripts/validate_p141_dataset.py` 판정 확정)
- [x] 기준선·결합 후보 짝 반복 2회(32 제품 호출)를 실행하고 기계 감사로 관문(잠금·안전·계약 판정·무손실·완결 순감소)을 판정한다. ([감사](../../../evidence/p141-audit.json), [판정](../../../evidence/p141-combined-evaluation.md); 전 관문 통과·기본값 불변)
- [x] 승급 검토 결과를 기록한다: 통과 시 수리 기본값 승급을 별도 변경으로 진행하고 계약 기본 off 유지 근거를 남긴다. ([원장](../../../docs/INTERVIEW_LEDGER.md), [인수](../../../docs/HANDOFF.md), P14.2 단계 진행)
