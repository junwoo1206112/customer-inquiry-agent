# P8.9 작업

- [x] 단일 검색 개입·고정 스냅샷·사전 필요조건·중단 조건을 OpenSpec/HANDOFF에 고정한다.
- [x] 검색/제품 짝 감사와 결정론적 관문 반례를 구현한다. (`python -m pytest -q tests/test_p89_retrieval_gate.py`: 2 passed)
- [x] dev-021/023 기준선·후보 각 3회 실제 제품 run을 수집해 감사한다. ([원시·비교](../../../evidence/p89-focused-retrieval-development.md): 후보 완결 0/3·0/3, 안전 이벤트 0/12)
- [x] P9 보류·A/B/C 검산 한계·원격 CI·인수 증거를 기록한다. (병렬 하위 에이전트는 도구 한도로 실행 불가, 주 작업자 체크만 완료; [Actions 50874229191](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50874229191) Python·Compose·OpenSpec strict 성공)
