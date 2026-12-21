## ADDED Requirements

### Requirement: PR-01 Public scope and trust

공개 실행은 접속 주체·소유권/역할, 합성 입력 한계, 호스팅/TLS/내부 네트워크, 비밀·남용·저장·복구의 운영 계약을 배포 전에 고정해야 한다(MUST). 로컬 데모의 공유 토큰과 공개 정적 페이지를 공개 API 인증 또는 배포 증거로 세어서는 안 된다(MUST).

#### Scenario: Missing hosting or principal model

- **WHEN** 공개 접속 주체·호스팅·권한 모델이 결정되지 않았으면
- **THEN** 준비 판정은 실패이고 외부 바인딩·공개 URL 배포는 수행하지 않는다.

### Requirement: PR-02 Public security and recovery evidence

모든 데이터/API/UI 경로의 인증/인가·세션/CSRF·남용·네트워크 격리와 백업/복원·장애 재조정·롤백을 합성 HTTP/운영 반례로 검증해야 한다(SHALL).

#### Scenario: Local CI only

- **WHEN** Python/Compose/OpenSpec CI만 성공했으면
- **THEN** 공개 HTTP/운영 복구 관문은 미검증으로 남는다.

### Requirement: PR-03 Quality gate before deployment

P8.2가 단일 원인을 확인하고 P9의 새 잠긴 평가가 사전 수치 게이트를 충족하기 전에는 품질 수용을 완료로 표시해서는 안 된다(MUST). 빠른 HOLD는 성공이 아니다(MUST).

#### Scenario: Mixed failure causes

- **WHEN** 반복 개발 결과에 독립된 timeout과 게이트 실패가 남으면
- **THEN** P9와 D1 품질 관문은 보류된다.
