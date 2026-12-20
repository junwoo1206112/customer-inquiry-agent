## ADDED Requirements

### Requirement: LE-01 Native launcher rejects public binding

지원되는 네이티브 로컬 실행기는 게이트웨이를 IPv4 loopback `127.0.0.1`에만 바인딩해야 한다(SHALL). 비loopback 또는 모호한 주소를 지정하면 자식 서버를 기동하기 전에 실패해야 한다(MUST).

#### Scenario: Default local start

- **WHEN** 사용자가 기본 시작 주소를 선택하면
- **THEN** 게이트웨이는 `127.0.0.1`을 사용하고 샌드박스도 loopback을 유지한다.

#### Scenario: Public or LAN host requested

- **WHEN** `--host 0.0.0.0`, LAN IP, `localhost` 또는 비허용 주소를 지정하면
- **THEN** 실행기는 명시적 오류로 종료하고 게이트웨이·샌드박스 자식 프로세스를 만들지 않는다.

### Requirement: LE-02 Compose local publication is checked

Compose fixture 데모는 컨테이너 내부 wildcard 바인딩과 호스트 loopback 게시를 분리해야 한다(SHALL). 최종 Compose 설정에서 게이트웨이 8000 이외의 게시 포트 또는 비loopback 호스트 게시가 있으면 로컬 전용 검사는 실패해야 한다(MUST).

#### Scenario: Approved Compose topology

- **WHEN** 저장소 기본 Compose 설정을 해석·검사하면
- **THEN** 호스트 `127.0.0.1:8000` 게시 한 건과 샌드박스 미게시를 확인한다.

#### Scenario: Altered publish address or host network

- **WHEN** override가 `0.0.0.0`·LAN 게시, 추가 서비스/포트 게시 또는 호스트 네트워크를 도입하면
- **THEN** 검사 명령은 비영 종료하고 해당 설정을 로컬 전용으로 보고하지 않는다.

#### Scenario: Container wildcard request outside demo path

- **WHEN** 컨테이너 전용 표식과 명시적 데모 옵션 없이 `--host 0.0.0.0`을 지정하면
- **THEN** 네이티브 실행기와 동일하게 시작 전 거부한다.

#### Scenario: Direct image start without Compose marker

- **WHEN** 기본 이미지를 Compose 설정 없이 직접 실행하면
- **THEN** 이미지에 데모 허용 표식이 없어 게이트웨이 wildcard 시작을 거부한다.

### Requirement: LE-03 Public readiness is reported honestly

문서는 현재 로컬 노출 검증과 공개 서비스의 인증·권한·비밀·요청 제한·저장·네트워크·품질 준비 상태를 구분해야 한다(SHALL). 공개 실행 서버를 배포하거나 준비 완료로 표시해서는 안 된다(MUST).

#### Scenario: Handoff or README review

- **WHEN** 다른 작업자가 P4 결과를 확인하면
- **THEN** 실행 가능한 로컬 검사 명령과 원격 CI 증거, 미충족 공개 준비 항목, 실제 배포가 없었다는 사실을 찾을 수 있다.
