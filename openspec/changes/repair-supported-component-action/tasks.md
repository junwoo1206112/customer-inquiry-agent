# P11 작업

- [x] 새 개발 6건의 gold·top1·중복·LF SHA와 위 수치 관문을 결과 전에 잠근다. ([사전 등록](../../../evidence/p11-preregistration.md), `1c31aed`)
- [x] 기본 off 국소 재제안·고정 진단·manifest를 구현하고 결정론적/HTTP 반례를 통과한다. (`python -m pytest -q tests/test_p11_action_retry.py`: 11 passed)
- [x] 실제 모델 기준선/후보 3쌍의 원시 결과·안전·사유·지연을 감사한다. ([평가](../../../evidence/p11-local-action-evaluation.md), `python evidence/p11_audit.py ...`; 개발 관문 실패)
- [x] A/B/C AI 판정과 기본값·P12 조건·한계·원격 strict CI를 기록한다. ([평가](../../../evidence/p11-local-action-evaluation.md), [Actions 51096377618](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51096377618) Python·Compose·OpenSpec strict 성공)
