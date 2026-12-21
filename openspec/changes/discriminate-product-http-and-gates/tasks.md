# P8.3 작업

- [x] OpenSpec·HANDOFF에 변경 이유·영향·한계를 먼저 고정한다. ([인수 기록](../../../docs/HANDOFF.md))
- [x] 기본 off 제품 HTTP 헤더 경계 계측과 시도별 allowlist 전파를 구현한다. (코드 `1370978`)
- [x] 전/후 헤더 timeout·기본 off·민감 정보·HOLD/POST 불변 계약 테스트를 통과한다. (`python -m pytest -q`, [증거](../../../evidence/p83-product-boundary-diagnosis.md))
- [x] 잠긴 개발 run 검색·게이트 분리 검산과 선택 실제 모델 run을 수행한다. ([원시·검산](../../../evidence/p83-product-boundary-diagnosis.md))
- [x] A/B/C 교차 판정, P9 상태, 재현 명령·증거·원격 CI를 기록한다. ([증거](../../../evidence/p83-product-boundary-diagnosis.md), [Actions 50798197742](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50798197742))
