# Change: Guard local execution exposure and assess public readiness

## Why

P4의 사용자 선택은 로컬 전용 노출 방지 구현과 공개 배포 준비 검증이다. 현재 네이티브 실행기는 `--host 0.0.0.0` 또는 LAN 주소를 허용하지만 생성·조회·제안 API는 인증 없이 접근 가능하고, 데모 기본 자격 증명과 공개용 요청 제한·CSRF·TLS·운영 저장 설계가 없다. Compose는 호스트 loopback에만 게시하지만 이 조건은 자동 회귀 검증하지 않는다.

## What changes

- 지원되는 네이티브 실행기는 게이트웨이 `127.0.0.1`만 허용하고 비loopback 지정은 자식 프로세스 기동 전에 실패시킨다.
- Compose 전용 컨테이너 내부 wildcard 바인딩은 명시적 경로로 제한하고, 최종 Compose 설정의 호스트 게시 주소와 샌드박스 미게시를 검사한다.
- 공개 배포의 인증·비밀·요청 제한·영속성·네트워크·품질 공백을 검증 가능 항목과 미결정으로 기록한다.

## Out of scope

- 공개 접근 가능한 실행 서버 배포나 도메인/TLS 설정
- 실고객 자료·실무 시스템 연결, 공개 서비스 수준 인증·rate limit을 구현 완료로 표시하기

## Impact

로컬 실행 스크립트, Docker 구성, 노출 검사·테스트, README·인수 문서, P4 증거. 기존 승인·HOLD·샌드박스 HTTP 계약은 유지한다.
