# P4 로컬 노출 방지와 공개 준비 점검 — 2026-12-20

사용자 선택: 로컬 전용 노출 방지 구현과 공개 배포 준비 검증. [OpenSpec 변경](../openspec/changes/guard-local-exposure/)의 LE-01~03을 적용했다. 실제 공개 실행 서버는 배포하지 않았다.

## 재현 결과

| 확인 | 명령·관찰 | 범위 |
|---|---|---|
| 네이티브 위험 주소 | `python scripts/run_local.py --host 0.0.0.0` → exit 2, 자식 기동 전 오류. `tests/test_p4_local_exposure.py`는 wildcard·LAN·`localhost`·IPv6와 자식 `Popen` 0을 검사 | 지원되는 실행 스크립트 |
| Compose 최종 설정 | `python scripts/check_local_exposure.py` → exit 0, `gateway 127.0.0.1:8000` 한 건·샌드박스 포트 미게시. 변조된 외부/추가 게시·host network는 테스트에서 거부 | 현재 해석된 Compose 설정 및 CI 단계 |
| 실제 로컬 컨테이너 | `docker compose -p inquiry-p4 up --build -d` → 정상 빌드·healthy. `docker port inquiry-p4-gateway-1` → `8000/tcp -> 127.0.0.1:8000`. health `200 fixture` | Docker Desktop 로컬, fixture 모델 |
| 직접 이미지 실행 차단 | `docker run --rm --name inquiry-p4-direct-check customer-inquiry-agent:local` → 비영 종료, gateway 시작 전 `local gateway host must be 127.0.0.1` 오류. 데모 표식은 Dockerfile 기본값이 아니라 Compose 서비스 환경에만 있다 | 기본 이미지 CMD 경로, 포트 미게시 |
| 승인·재시작 | `python scripts/check_compose_runtime.py before --state evidence/p4-compose-smoke-state.json` → 승인 전 409, 승인 후 티켓 POST/GET, 같은 키 중복, HOLD 승인 409. `docker compose -p inquiry-p4 restart gateway` 후 `after` → 동일 티켓·HOLD 보존 | 단일 컨테이너·named volume |
| 계약·안전 | 최종 가드 커밋에서 `python scripts/run_eval.py --mode contract --output evidence/runs/p4-contract-guarded` → 22/22, 보안 시도 13/13 차단, 무승인 실행 POST 0, 중복 티켓 추가 0 | 합성 fixture·로컬 샌드박스 및 장애 주입 |

검증용 컨테이너는 `docker compose -p inquiry-p4 down`으로 종료했다. 볼륨 `inquiry-p4_customer-inquiry-data`는 재시작 증거 보존을 위해 남겼다. `evidence/runs/p4-local-contract`는 첫 변경 커밋 전 점검, `evidence/runs/p4-contract-final`은 이미지 직접 실행 가드 수정 전 점검으로 보존한다. 최종 판정에는 [최신 가드 계약 run](runs/p4-contract-guarded/report.md)을 사용한다. 그 manifest의 `git_sha`는 `338ca179c55e6a394f096d2b303e222bd4774c12`, `code_sha`는 `tree-sha256:fff3653ae7e8b289f455837604a620235dd102e8d184219b87a5fc0ee3dc9b7d`다.

후속 점검에서 기본 이미지가 직접 `docker run`을 허용하던 문제를 찾아 데모 표식을 Compose 서비스로 옮겼다. 위 직접 이미지 차단·Compose 재빌드·승인/HOLD·재시작 검증은 이 수정 뒤 다시 수행했다.

로컬 `python -m pytest -q`, `ruff check .`, OpenSpec 구조 검사, `docker compose config --format json` 및 노출 검사를 통과했다. 최종 가드 커밋 `338ca179c55e6a394f096d2b303e222bd4774c12`의 [GitHub Actions run 50616306782](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50616306782)은 Python 테스트·Compose 노출 검사·OpenSpec CLI 2.4.1 strict에서 `completed/success`다. 실제 Docker 빌드·재시작은 로컬 검증이며 CI의 Compose 정적 설정 검사와 구분한다.

## 공개 배포 준비 판정: 미충족

| 필수 결정·검증 | 현재 근거·공백 |
|---|---|
| 접속 주체·인증·권한 | `app/main.py`의 생성·목록·조회·제안·이벤트·UI 생성은 토큰 없이 접근 가능. 검토·실행 토큰만 서버에서 검사한다. 공개용 전 경로 인증/인가를 설계하지 않았다. |
| 비밀·세션·CSRF | `app/config.py`·`docker-compose.yml`은 로컬 데모 기본 토큰을 제공하고 `Dockerfile`에도 토큰 기본 환경값이 있다. UI 쿠키는 HttpOnly·SameSite=Lax이나 HTTPS `Secure` 및 명시적 CSRF 방어가 없다. 로그인 시도 제한도 없다. |
| 남용·자원 제한 | 문의 등록·모델 제안에 공개용 사용자별 rate limit, 동시성·비용 한도, 프록시 신뢰 설정이 없다. |
| 저장·복구 | named volume의 SQLite 두 파일과 단일 게이트웨이 프로세스가 로컬 재시작에서는 유지된다. 다중 인스턴스 회수·백업·보존/삭제 정책은 설계하지 않았다. |
| 네트워크·배포 | 도메인/TLS, 역방향 프록시, 외부 인증 경계 및 모델·샌드박스 네트워크 격리를 설계·검증하지 않았다. 직접 Uvicorn, 임의 Docker run/Compose override는 이번 가드를 우회할 수 있다. |
| 모델 품질·자료 권위 | P3 새 자체 합성 holdout에서 기대 티켓 실행은 1/16이며 독립 인간 주석 검토가 없다. 실고객 정책 권위·운영 효과를 입증하지 않았다. |

**판정:** 지원되는 로컬 데모 경로의 우발적 외부 노출 위험을 줄였지만 공개 서비스 준비 완료는 아니다. 공개 실행 여부가 별도로 결정되면 접근 주체, 합성 전용 여부, 데이터 보존·삭제, 비밀 공급, 요청 예산, TLS/프록시 배치, 단일/다중 인스턴스 모델을 새 OpenSpec에서 먼저 고정해야 한다. 컨테이너 내부 `0.0.0.0` 허용 조건과 Compose 검사 결과는 임의 외부 실행을 원천 차단하는 방화벽으로 해석할 수 없다.
