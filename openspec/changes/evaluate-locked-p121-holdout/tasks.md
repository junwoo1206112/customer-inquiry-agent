# P12.1 작업

- [x] 새 합성 holdout 8건·감사기를 결과 전에 잠그고 사전 등록을 기록한다. ([사전 등록](../../../evidence/p121-preregistration.md), `python scripts/validate_p121_dataset.py` 판정 확정, 코드 `231e16e`)
- [x] 기준선·후보 짝 반복 2회(32 제품 호출)를 실행하고 기계 감사로 관문(잠금·안전·계약 판정·성공 무손실·승인 결속)을 판정한다. ([감사](../../../evidence/p121-audit.json), [판정](../../../evidence/p121-holdout-evaluation.md); 전 관문 통과·기본 off)
- [x] 기계 판정·측정값·승급 권고를 분리해 원장·인수 문서·CI에 기록하고 P13 결정 입력으로 남긴다. ([원장](../../../docs/INTERVIEW_LEDGER.md), [인수](../../../docs/HANDOFF.md), [Actions 52105532077](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52105532077): Python·Compose·OpenSpec strict 성공)
