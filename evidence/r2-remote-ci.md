# R2 GitHub Actions 원격 CI — 2026-12-19

## 대상과 실행

- 공개 저장소: `junwoo1206112/customer-inquiry-agent` (`https://github.com/junwoo1206112/customer-inquiry-agent`). 사용자가 새 저장소를 생성하고 URL을 제공했다.
- 이 작업 폴더에서 `main` Git 저장소를 초기화해 원격 `origin`에 연결했다. 첫 커밋은 `fffaac8c22f75547f079cd5e2b6e37352045d9c3` (`Initial customer inquiry agent implementation`)이며 127개 파일을 포함한다.
- 첫 커밋 전 `git diff --cached --check` 통과. `.env.example` 외에 환경 파일, SQLite DB, 로그, 임시 산출물은 스테이징 목록에 없었다. 예시는 로컬 데모 기본값만 담는다. 공개 자료는 합성 코퍼스·평가 산출물이며 실제 고객 자료·실무 시스템 결과가 아니다.
- 로컬 Linux 사전 점검: Docker `python:3.12-slim` 컨테이너에 파일을 복사해 `python -m pip install -e ".[dev]"`와 `python -m pytest -q -p no:cacheprovider` 실행, exit 0(실제 Ollama 호출 1건 skip). 읽기 전용 bind mount에서 직접 editable install한 첫 시도는 egg-info 생성 권한 때문에 실패했으며, 복사한 작업 디렉터리에서 재실행해 통과했다. 로컬 점검을 원격 성공으로 세지 않았다.

## 확인된 원격 결과

| 항목 | 실측 |
|---|---|
| Workflow | `contract-tests`, `.github/workflows/ci.yml`, push run 번호 1 |
| Run | [50481185664](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50481185664), `completed / success`, 2026-12-19 11:21:30Z 생성·11:22:17Z 갱신 |
| head SHA | `fffaac8c22f75547f079cd5e2b6e37352045d9c3` — 첫 커밋과 일치 |
| Job | `pytest`, ID `155763387857`, `completed / success` |
| Python | `Run Python tests` 단계 `completed / success`; 로그에 `python -m pytest -q`와 최종 테스트 진행줄 `[100%]` 확인. 실제 Ollama smoke 1건은 설정상 skip |
| OpenSpec | `Install OpenSpec CLI 2.4.1` 및 `Validate OpenSpec strict` 단계 각각 `completed / success`. 로그: `Change 'build-customer-inquiry-agent' is valid`, `OpenSpec structural validation: ok`, `OpenSpec CLI strict validation: ok` |

확인 경로는 GitHub Actions run API, 해당 run의 jobs/steps, job 로그다. 저장소·코드·문서의 Git SHA와 원격 run의 head SHA를 구분해 기록했다. GitHub Actions는 모델 없는 계약 테스트와 OpenSpec 검증만 실행한다. 실제 로컬 Ollama 평가와 R1 Compose 런타임 검증은 별도 증거다.

첫 run의 npm 로그에는 OpenSpec 2.4.1의 요구 버전 `node >=22.20.0` 대비 CI의 Node `v20.20.2`에 대한 `EBADENGINE` 경고가 있었다. run은 성공했지만 CI 설정을 `22.20.0`으로 수정하고 후속 run으로 다시 검증했다.

## Node 요구 버전 보강 후 원격 재검증

- 수정 커밋 `3675faa028ad180b0848cee871e6c80dc7bd9053`에 `.github/workflows/ci.yml`의 Node `22.20.0`, R2 문서·작업 상태를 반영했다.
- [Actions run 50481477927](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50481477927), run 번호 2, `head_sha=3675faa028ad180b0848cee871e6c80dc7bd9053`, `completed / success` (2026-12-19 11:24:42Z 생성·11:25:21Z 갱신).
- Job `pytest` ID `155764288328` 성공. `Run Python tests`, `Install OpenSpec CLI 2.4.1`, `Validate OpenSpec strict` 단계가 각각 `completed / success`였다. 로그에 pytest `[100%]`, `Change 'build-customer-inquiry-agent' is valid`, `OpenSpec structural validation: ok`, `OpenSpec CLI strict validation: ok`가 있다. 새 job 로그에서 `EBADENGINE`은 발견되지 않았다.
- 이 문서의 결과 기록은 위 검증 커밋 뒤에 작성됐다. 검증 대상 SHA는 위에 명시한 두 커밋이며, 사후 문서 커밋을 거꾸로 검증했다고 주장하지 않는다.
