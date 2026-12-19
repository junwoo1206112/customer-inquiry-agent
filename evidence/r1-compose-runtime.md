# R1 Compose 런타임 검증 — 2026-12-19

## 환경과 범위

- Windows 11, Docker Desktop Linux Engine 29.9.3, Compose 5.7.0, Python 3.12. fixture provider와 합성 한국어 문의만 사용했다. 실제 Ollama 평가가 아니다.
- 최종 검증 프로젝트 `inquiry-r1-final-20261219`, 새 named volume `inquiry-r1-final-20261219_customer-inquiry-data`, 이미지 `customer-inquiry-agent:local` (`sha256:be4c688f3c3d619b423ab684facdb78e107a8e5e7faa399ce8f888334126fa6e`). 저장소 제공 기본 검토자 토큰을 로컬 데모에만 사용했다. 토큰 값은 이 증거에 기록하지 않는다.
- 이 폴더에는 `.git`이 없으므로 Git SHA는 확인할 수 없다. 아래 검증은 현재 로컬 파일과 빌드 이미지를 대상으로 한다.

## 실행 명령과 관찰

| 순서 | 명령 | 관찰 |
|---|---|---|
| 설정 | `docker compose config --quiet` | exit 0. 게이트웨이 게시 포트 `127.0.0.1:8000` 1개. |
| 빌드·시작 | `docker compose -p inquiry-r1-final-20261219 up --build -d` | exit 0. 컨테이너 `b7c730cfe3ea...` 생성, health `healthy`. |
| 초기 상태 | `docker compose -p inquiry-r1-final-20261219 exec -T gateway python -c "...select count(*) from tickets..."` | 새 볼륨의 티켓 수 **0**. 호스트 `GET /health`는 HTTP 200, `model_provider=fixture`. |
| 실제 HTTP 흐름 | `python scripts/check_compose_runtime.py before --state "$env:TEMP\inquiry-r1-final-20261219-state.json"` | exit 0. 승인 전 실행 `409 NOT_APPROVED`; 승인 후 `EXECUTED`, 티켓 POST·GET 및 `live=true`; 같은 키 재실행 `duplicate=true`; 별도 정책 상충 문의 `HOLD`, 승인 `409 GATE_HOLD_BLOCKS_APPROVAL`, 실행 없음. 이후 티켓 수 **1**. |
| 재시작 | `docker compose -p inquiry-r1-final-20261219 restart gateway` | exit 0. 동일 컨테이너 ID, 시작 시각 `2026-12-19T11:03:26.208519357Z` → `2026-12-19T11:03:51.105953736Z`. |
| 영속성 | `python scripts/check_compose_runtime.py after --state "$env:TEMP\inquiry-r1-final-20261219-state.json"` | exit 0. 문의 `EXECUTED`, 동일 티켓 `live=true`, 같은 키 `duplicate=true`, 별도 HOLD 유지. 샌드박스 DB 티켓 수 **1** 및 동일 ID. |
| 노출 | `docker inspect ... --format '{{json .NetworkSettings.Ports}}'`; `docker compose -p inquiry-r1-final-20261219 port gateway 8000`; `... port gateway 8090` | `8000/tcp`은 `127.0.0.1:8000`에만 게시. `8090`은 `no port 8090/tcp`으로 비게시(exit 1, 예상 결과). 재시작 뒤 health `healthy`. |

합성 식별자: 문의 `inq_ee9f868d62ba445b`, 티켓 `TKT-AF9F8CB73B5F`, 멱등키 `compose-4a2fdb56401348c08bd92c3f687db97c`, HOLD 문의 `inq_facd5f08ae674cc1`. 상태 JSON은 임시 폴더에 있고 비밀값을 포함하지 않는다. 초기 0건, 정상 실행과 차단·중복 점검을 모두 마친 뒤 1건, 재시작 뒤 1건이었다.

차단·중복의 티켓 수 불변도 같은 보존 볼륨에서 단계별로 추가 확인했다. `docker compose -p inquiry-r1-final-20261219 up -d` 직후에는 health 준비 전에 HTTP 연결이 끊겼으므로 `docker compose ... ps`가 `healthy`가 된 뒤 재실행했다. 기준 티켓 수 **1** → 새 합성 문의 `inq_f2b40ab8f30f45bf`의 미승인 실행 `409 NOT_APPROVED` 뒤 **1** → 기존 HOLD 문의 승인 `409 GATE_HOLD_BLOCKS_APPROVAL` 뒤 **1** → 기존 멱등키 재실행 `200 duplicate=true`, 같은 티켓 ID 뒤 **1**. 각 단계 후 `docker compose -p inquiry-r1-final-20261219 exec -T gateway python -c "import sqlite3; c=sqlite3.connect('/app/data/sandbox_tickets.db'); print(c.execute('select count(*) from tickets').fetchone()[0])"`로 직접 조회했다.

첫 탐색 실행에서는 재시작 직후 health가 `starting`인 동안 즉시 `after`를 호출해 연결 오류가 났다. 점검기에 30초 이내 fixture health 준비 대기를 추가했고 최종 새 프로젝트 실행은 통과했다. A/B/C 검토가 찾은 `live=false` 거짓 양성 가능성도 `before`·`after`의 `live=true` 강제로 수정했다.

추가로 재조정에서 `by-key`가 티켓 ID를 반환해도 후속 GET이 실패하면 성공 확정을 막도록 보강했다. `python -m pytest -q` 전체 통과(1 skipped), `python -m ruff check app sandbox_app scripts tests` 통과, OpenSpec CLI 2.4.1 `validate build-customer-inquiry-agent --strict` → `Change 'build-customer-inquiry-agent' is valid` (exit 0). `tests/test_tool_execution.py`의 자동·수동 GET 실패 회귀 사례가 포함된다. 전체 테스트의 정확한 건수는 테스트 실행 시점의 터미널 출력에 의존하며, 이 파일은 통과 여부만 기록한다.

`docker compose -p inquiry-r1-final-20261219 down`을 실행해 최종 컨테이너와 네트워크를 종료했다. 추가 단계별 카운터 검증을 위해 같은 볼륨으로 잠시 다시 기동했다가 종료했다. `docker volume ls`에서 최종 볼륨 `inquiry-r1-final-20261219_customer-inquiry-data`가 남아 있음을 확인했다. 최초 탐색 프로젝트 `inquiry-r1-20261219`도 `down`했고 그 볼륨 `inquiry-r1-20261219_customer-inquiry-data`를 보존했다. 두 볼륨은 합성 데모 데이터만 포함한다. `down`에 `-v`를 붙이지 않으면 named volume이 보존된다.
