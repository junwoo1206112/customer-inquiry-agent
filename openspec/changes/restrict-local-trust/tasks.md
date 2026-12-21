# S1 작업

- [x] 위협 모델·기본/제한 모드의 보안 주장과 OpenSpec 계약을 선행 고정한다. ([S1 증거](../../../evidence/s1-local-trust-boundary.md), 선행 커밋 `1c8e3e0`)
- [x] 제한 모드 비밀 검사·서버 인증/UI 보호·샌드박스 서명 POST를 구현한다. (`app/main.py`, `app/gateway_proof.py`, `sandbox_app/main.py`)
- [x] 합성 익명/기본 비밀/직접 POST·변조/재전송·HOLD/승인/멱등 HTTP 회귀를 검증한다. (`python -m pytest -q tests/test_s1_restricted_local.py tests/test_tool_execution.py tests/test_ui_and_docs.py`; 전체 Python 테스트 통과)
- [x] 지원 범위·잔여 공격 경로·CI·인수 증거를 기록한다. ([S1 증거](../../../evidence/s1-local-trust-boundary.md), [Actions 50733274409](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50733274409) 성공)
