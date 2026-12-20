# Design: local exposure guard

## 경계

지원되는 네이티브 시작점 `scripts/run_local.py`는 `--host`가 정확한 IPv4 loopback `127.0.0.1`이 아니면 `argparse` 오류로 종료한다. 포트·모델/샌드박스 설정 검증보다 먼저 실행해 자식 프로세스·DB 변경을 막는다. `localhost` 문자열이나 다른 loopback 별칭은 모호한 DNS/주소 선택을 피하기 위해 허용하지 않는다.

Docker Compose는 컨테이너 내부 게이트웨이 `0.0.0.0:8000`이 필요하다. `--container-local-demo` 경로는 Compose 서비스 설정에서만 주입하는 `LOCAL_CONTAINER_DEMO=1`와 Docker 컨테이너 표식 `/.dockerenv`가 모두 있을 때만 그 주소를 허용한다. 기본 이미지에는 이 표식이 없어 단순 `docker run -p ...`은 시작을 거부한다. 이 조건은 악성 설정자를 막는 인증 경계가 아니라 실수 방지 조건이다. 실제 호스트 공개 범위는 Compose `ports`의 `host_ip=127.0.0.1` 검증으로 결정한다. 샌드박스는 계속 컨테이너 loopback `8090`이며 게시하지 않는다. 직접 `uvicorn` 실행, 별도 Compose override, 호스트 네트워크 등 지원 경로 밖의 명령은 이 가드의 보장 범위가 아니다.

## 구성 검증

`scripts/check_local_exposure.py`는 `docker compose config --format json`의 최종 해석 결과를 검사한다. 게이트웨이 8000의 유일한 게시 주소가 `127.0.0.1:8000`인지, 다른 서비스·포트 게시나 `network_mode: host`가 없는지 확인한다. 비밀값은 출력하지 않는다. 검사 실패는 비영 종료하고 이 구성을 로컬 전용으로 인정하지 않는다. 이는 배포 전에 사용하는 검증이며 `docker compose up` 자체의 강제 정책은 아니다. CI에서 동일 스크립트를 실행한다.

## 공개 준비 판정

현재 공개 준비 상태는 불합격으로 고정한다. 인증 없는 생성·조회·제안·이벤트/API/UI 경로, 데모 기본 토큰, 세션 쿠키의 Secure/CSRF 및 로그인 제한 부재, 공개용 요청량 제한, TLS/프록시 신뢰 경계, SQLite 다중 인스턴스·백업/삭제, 모델 품질 1/16은 별도 설계·검증 과제다. 이번 구현은 각 공백을 근거와 재현 명령으로 기록하지만 공백을 해결했다고 주장하지 않는다. 공개 실행 여부의 차후 결정은 새 OpenSpec에서 다룬다.
