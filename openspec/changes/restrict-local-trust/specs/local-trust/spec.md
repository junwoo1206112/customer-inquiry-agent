## ADDED Requirements

### Requirement: LT-01 Explicit restricted mode

제한 로컬 모드는 기본 off여야 하고(SHALL), 선택하면 누락·공개 기본·중복 비밀을 시작 전에 거부해야 한다(MUST). 인증 없는 데이터 API 읽기/쓰기·UI 접근을 서버에서 차단해야 한다(MUST).

#### Scenario: Anonymous data access

- **WHEN** 제한 모드에서 익명 호출자가 문의 목록/상세/이벤트/티켓을 조회하거나 문의 생성·제안을 요청하면
- **THEN** 원문·제안·모델 실행 없이 인증 오류가 반환된다.

### Requirement: LT-02 Bound sandbox write

제한 모드에서 샌드박스는 토큰과 별도의 게이트웨이 서명 증명을 검증한 POST만 허용해야 한다(MUST). 서명은 timestamp·request id·정확한 요청 body에 결속되어야 하고(SHALL), 누락·만료·변조는 티켓/POST 감사 기록 전에 거부해야 한다(MUST).

#### Scenario: Direct token-only POST

- **WHEN** 유효한 샌드박스 토큰만 가진 호출자가 직접 티켓을 요청하면
- **THEN** 티켓과 검증된 POST 감사 기록은 0이다.

### Requirement: LT-03 Honest synthetic boundary

합성 표지와 PII 패턴은 실제 개인정보 완전 차단의 근거로 표시해서는 안 된다(MUST). 제한 모드에서도 HOLD·승인 결속·멱등·loopback 경계를 유지해야 한다(MUST).

#### Scenario: HOLD in restricted mode

- **WHEN** 제한 모드의 HOLD 제안을 승인/실행하려 하면
- **THEN** 서버가 거부하고 샌드박스 POST·티켓은 생성되지 않는다.
