# P11.4 작업

- [x] 새 합성 10건·질문별 의미 gold/top1·LF SHA·과거/내부 중복과 수용/중단 조건을 결과 전에 고정한다. ([사전 등록](../../../evidence/p114-preregistration.md), 코드 `ba6baae`)
- [x] 기본 off v4 emitted-citation 진단·manifest·허용 목록/HTTP 반례와 원시 감사기를 구현한다. ([재등록](../../../evidence/p114-preregistration-amendment.md), 코드 `ac5e946`, `python -m pytest tests/test_p114_audit.py tests/test_p114_citation_diagnostics.py -q`)
- [x] 실제 로컬 모델·loopback 10건×3회 원시 결과를 감사하고 A/B/C로 단일 결함 시작 조건을 판정한다. ([정식 감사](../../../evidence/p114-audit.json), [판정](../../../evidence/p114-component-interactions.md); 진단 수용, 후보 시작 조건 실패)
- [x] 결과·한계·기본값·P12 조건·인수 문서와 원격 Python/OpenSpec strict CI를 기록한다. ([판정](../../../evidence/p114-component-interactions.md), [Actions 52008542043](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52008542043): Python·Compose·OpenSpec strict 성공)
