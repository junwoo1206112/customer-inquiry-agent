# P11.1 작업

- [x] 새 합성 통제 8건의 gold·top1·LF SHA·과거 중복과 판정 관문을 결과 전에 고정한다. (`python scripts/validate_p111_dataset.py`; [사전 등록](../../../evidence/p111-preregistration.md))
- [x] v2/v3 허용 목록·상태/category/action/사유·안전 관계 원시 감사기와 변조 반례를 구현한다. (`python -m pytest -q tests/test_p111_audit.py`: 10 passed; `scripts/audit_p111_runs.py`, 사후 허용 목록/노출 관문 교정 포함)
- [x] 동일 조건의 실제 Ollama·샌드박스 기준선/후보 3쌍을 실행하고 원시/요약을 검산한다. ([진단](../../../evidence/p111-mixed-failure-diagnosis.md), [감사 JSON](../../../evidence/p111-audit.json), 사전 등록 코드 `10f934a`; 개발 관문 실패)
- [x] A/B/C 판정, 기본값·P12 조건, README/HANDOFF/원장·원격 strict CI를 기록한다. ([진단](../../../evidence/p111-mixed-failure-diagnosis.md), [Actions 51151843912](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51151843912) Python·Compose·OpenSpec strict 성공)
