# S1 제한 로컬 신뢰 경계

[S1 OpenSpec](../openspec/changes/restrict-local-trust/)은 기본 합성 로컬 데모에서 관측된 익명 조회/등록/제안, 공개 예시 비밀, 샌드박스 직접 토큰 POST를 별도 `LOCAL_TRUST_MODE=restricted`에서 보강한다. 기본 `demo`는 기존 평가와 영상의 계약을 유지한다. 제한 모드도 외부 공개 서버가 아니다.

## 위협·구현 경계

| 경계 | 기본 데모에서 관측된 반례 | 제한 로컬 모드의 조치·잔여 위험 |
|---|---|---|
| 게이트웨이 데이터 | 익명 `/inquiries` 목록/상세/이벤트/티켓, 등록·제안, UI 조회 가능 | 서버 미들웨어가 API `X-Reviewer-Token`, UI 서명 세션을 검사한다. 단일 검토자 권한이며 다중 사용자 소유권은 없다. `/health`는 최소 상태만 반환한다. |
| 브라우저 상태 변경 | UI의 합성 문의 등록·제안·승인·실행 등은 세션만 검사하거나 미인증도 가능 | 제한 모드에서는 모든 UI 쓰기에 세션 결속 CSRF 토큰을 검사한다. API 토큰과 쿠키는 혼용하지 않는다. 공개용 TLS/`Secure` 쿠키·로그인 시도 제한·세션 폐기는 D1 관문이다. |
| 샌드박스 직접 POST | 예시 샌드박스 토큰만 있으면 게이트웨이 승인 없이 합성 티켓 생성 가능 | 제한 모드는 토큰 외에 별도 비밀의 HMAC(timestamp·request id·정확한 본문)을 검증하고, 누락/만료/변조를 감사 POST 전에 차단한다. 비밀을 읽을 수 있는 동일 호스트 프로세스와 서버 침해는 방어하지 못한다. 재전송은 기존 멱등키에 결속된다. |
| 비밀·입력 | 예시 토큰과 합성 표지 자기 선언, 이메일/휴대전화/주민등록번호 패턴만 차단 | 제한 모드는 누락·예시·짧거나 같은 비밀을 시작 전에 거부한다. `synthetic=true`와 패턴 검사는 실제 개인정보 완전 차단이 아니다. 신뢰받는 로컬 작성자만 합성 입력을 해야 한다. |

`LOCAL_TRUST_MODE=restricted`에서 검토자 토큰, 샌드박스 토큰, 세션 비밀, 게이트웨이 증명 키를 각각 다른 24자 이상의 비공개 값으로 설정한다. `SESSION_SECRET`은 환경에서 명시적으로 제공해야 한다. 비밀은 Git에 넣지 않는다. `python scripts/run_local.py --provider fixture` 또는 동등한 loopback 구성에서 사용한다. 제한 모드의 `GET /health`와 로그인 화면/정적 파일만 공개한다. 샌드박스는 계속 loopback이다.

## 합성 HTTP 검증

`python -m pytest -q tests/test_s1_restricted_local.py tests/test_tool_execution.py tests/test_ui_and_docs.py`는 익명 API/UI 데이터 차단, 잘못된/기본 비밀 시작 실패, 무증명·만료·본문 변조 직접 POST의 티켓/감사 0, 승인 게이트웨이 POST 1·동일 키 중복 티켓 0, HOLD 승인 409, 유효 세션·CSRF와 누락/교차 Origin 토큰 403을 확인한다. `python -m pytest -q` 전체 회귀, `python -m ruff check .`, `python scripts/validate_openspec.py`, `python scripts/check_local_exposure.py`, `docker compose config --quiet`도 통과했다.

증거·구현 커밋 `3390841f4e8061a06b97787807c1307b18c5a599`의 [Actions run 50733274409](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50733274409)는 Python 전체 테스트·Compose 노출 검사·OpenSpec CLI 2.4.1 strict 성공이다. 실제 공개 네트워크 시험은 수행하지 않았다.

이 결과는 로컬 환경에서 비밀을 공유하지 않는 프로세스 사이의 경계를 보강한 증거다. 동일 사용자 권한으로 프로세스 환경 비밀을 읽는 악성 프로그램, 실제 개인정보의 모든 변형, 다중 사용자 소유권, 공개 노출과 운영 복구는 검증하지 않았다. [D1 공개 준비 계약](../openspec/changes/prepare-public-runtime/)에서 별도 관문으로 유지한다.
