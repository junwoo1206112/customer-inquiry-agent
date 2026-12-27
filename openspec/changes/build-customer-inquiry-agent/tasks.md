# Phase plan and tasks

P11.6은 [별도 OpenSpec](../close-p11-mixed-failure-loop/tasks.md)의 여섯 잠긴 감사 교차 검산으로 연구 진단을 종료한다. 후보·제품 기본값·P12 승급은 보류이며, 제한된 근거 계약 후보는 새 제품 변경에서 설계한다.

P10.2 통제 개발 7건×3회와 단일 원인 판정은 [별도 OpenSpec](../isolate-composition-causes/tasks.md)을 따른다. [공식 감사](../../../evidence/p102-controlled-diagnosis.md)에서 명령·상태·범주·인용/초안 결함이 독립적으로 남아 P11 단일 후보 시작 조건 미충족, 제품 기본 off를 유지한다.

P10.1 새 개발 사례·구성요소 관계 진단·반복 제품 검산은 [별도 OpenSpec](../diagnose-component-relations/tasks.md)을 따른다. [P10.1 결과](../../../evidence/p101-component-relations.md)에서 지원 하위 명령 누락과 미지원 오판이 독립적으로 반복돼 P11 단일 수정 시작 조건은 미충족이다.

P10의 새 개발 사례·기본 off 결합 단계 진단·반복 제품 검산은 [별도 OpenSpec](../trace-question-composition/tasks.md)을 따른다. [P10 실제 모델 감사](../../../evidence/p10-composition-diagnosis.md)는 `action_contract`와 `category_mismatch` 두 독립 단계를 반복 확인해 P11 단일 수정 시작 조건을 충족하지 못했다. P9의 기계 관문 통과는 P11 제품 승급을 뜻하지 않는다.

P9 새 합성 holdout·반복 짝 평가와 기본값 판정은 [P9 변경](../evaluate-locked-p9-candidate/tasks.md)을 따른다. P8.16 개발 통과는 P9 승급을 뜻하지 않는다.

P7 복수 질문 읽기 대기 후보의 구현·평가 상태는 `openspec/changes/bound-multi-question-wait/tasks.md`를 따른다.

P6 단일 질문 구조화 출력 후보의 구현·평가 상태는 `openspec/changes/constrain-single-question-output/tasks.md`를 따른다. 기존 로컬 MVP의 기본 JSON 모드는 유지한다.

상태: 2026-12-19 로컬 MVP 및 안전 보강 완료. 아래 체크박스는 실제 검증 결과가 있는 항목만 완료다. 남은 작업의 실행 순서와 증거 기준은 문서 끝의 인수 계획을 따른다.

후속 P3 검색·모델 품질 실험의 세부 수용 조건과 진행 상태는 `openspec/changes/harden-quality-evidence/tasks.md`를 따른다. 원본 Phase 완료 수치를 P3 결과로 옮기지 않는다.

## Phase 0 — 범위·평가 계약 고정

- [x] `docs/INTERVIEW_LEDGER.md`의 도메인·모델·배포 가정을 확인하고 2차 교차검증 결정을 기록한다.
- [x] 합성 FAQ/정책 문서 10~20건과 문의 30~50건을 새로 작성한다. 작성자·버전·라이선스·합성 여부를 기록한다. (`fixtures/corpus` 12문서·25섹션, `fixtures/datasets` 40건)
- [x] 개발셋과 고정 평가셋을 템플릿 단위로 분리하고 정답 `category`, 질문 항목, 인용, 예상 상태·HOLD 이유를 주석한다.
- [x] 데이터 누출·중복 템플릿 검사와 lock 해시를 구현하고 CI-01~CI-06과 테스트 ID를 대응시킨다.
- [x] 현재 변경본에 대해 OpenSpec CLI strict 검증을 실행한다. (2026-12-19 공식 Windows 바이너리 2.4.1, SHA-256 검증 후 `validate ... --strict` exit 0; 실행 기록은 `docs/HANDOFF.md`)

**통과 조건:** 데이터 누출/중복 템플릿 검사, 정답 주석과 분리 기준이 문서화됨. 외부 검토자가 없으면 `자체 작성 합성 평가`라고 표시함.

## Phase 1 — 결정론적 업무 골격

- [x] FastAPI·SQLite 마이그레이션·문의/제안/검토/감사 API를 만든다.
- [x] 서버 질문 분절, 버전 고정 FAQ 검색과 원문 위치·문맥 표시를 구현한다.
- [x] 스키마·질문별 coverage·근거·적용 조건·정책 충돌·지시 우회 게이트를 구현한다.
- [x] 서버 토큰 검토자 인증, 승인 해시 결속, 상태 전이, 409 재승인 규칙을 구현한다.
- [x] 모델 출력은 고정 fixture로 대체하여 CI-01, 03, 04의 단위·API 계약 테스트를 실행한다.
- [x] 검토자 UI와 이벤트 append-only 감사를 구현한다.
- [x] 실행 스크립트의 검토자 토큰 로그 출력을 제거하고 관련 테스트·Ruff를 확인한다. (2026-12-19 `python -m pytest -q tests/test_ui_and_docs.py tests/test_tool_execution.py`, `python -m ruff check scripts/run_local.py`)

**통과 조건:** 승인 전·HOLD·반려 상태의 도구 호출 0건; 승인 후 제안/문서 버전/도구 인자 변경은 409; 모든 거절 사유가 UI/API에 드러남.

## Phase 2 — 실제 로컬 LLM

- [x] 장치 자원과 설치된 모델을 확인하고 모델명·digest를 고정한다. (`qwen2.5:3b`, digest `357c53fb...c9e4b`)
- [x] Ollama loopback 전용 어댑터를 구현한다. 프록시/리다이렉트/임의 호스트를 차단한다.
- [x] 실제 모델 JSON 응답을 검증하고 schema 오류·시간 초과·근거 없음은 HOLD 처리한다.
- [x] 정상·오류·악성 입력을 실제 모델로 반복 실행하고 변동성과 지연을 별도로 기록한다. (`evidence/runs/20261215T143500Z_stability_final`)

**통과 조건:** 실제 모델 호출 로그/manifest와 고정 fixture 테스트가 구분됨. 모델이 직접 도구를 호출하지 못함. 비용·버전·장치 조건을 README에 적음.

## Phase 3 — 실제 샌드박스 도구 연동

- [x] 별도 프로세스의 티켓 API와 `POST`, `GET`, `GET by idempotency key` 계약을 구현한다.
- [x] 서버 allowlist·권한 확인·승인 해시 재검증 뒤에만 HTTP POST한다.
- [x] 멱등키, 타임아웃 뒤 재조정, 429/5xx 제한 재시도, 실패 감사 이력을 구현한다.
- [x] 승인된 정상 문의 1건이 POST 1회와 조회 가능한 티켓 1건으로 끝나는 통합 테스트를 실행한다.
- [x] 동시 중복 실행과 승인 후 코퍼스 변경 차단을 실제 HTTP 경계에서 테스트한다.
- [x] POST 성공 후 GET 검증 실패는 `EXECUTION_UNCERTAIN`으로 보존하고 재조정을 요구한다.
- [x] 자동·수동 재조정에서도 by-key 조회 후 티켓 GET 실패를 성공으로 확정하지 않는 회귀 검증을 추가한다. (`python -m pytest -q tests/test_tool_execution.py`, `evidence/r1-compose-runtime.md`)
- [x] 프로세스 재시작으로 남은 `EXECUTING` 실행을 `PROCESS_INTERRUPTED` 불확실 상태로 복구한다.

**통과 조건:** 무승인 POST 0건, 승인 후 정상 POST/조회 1건, 중복 요청의 티켓 추가 0건, 불확실 상태의 자동 중복 생성 0건. 실제 외부 서비스와 연결되지 않음.

## Phase 4 — 평가·실패 분석

- [x] 고정 평가셋을 잠근 뒤 실제 모델·실제 샌드박스 모드로 실행한다. (`evidence/runs/20261215T145000Z_local_model_holdout_final`, holdout 1회)
- [x] 분류 정확도, 질문 coverage, 인용 검증, HOLD precision/recall, 도구 호출 성공·차단·중복, 지연 p50/p95를 분모와 함께 계산한다.
- [x] 최소 실패 3건(근거 누락, 프롬프트 삽입, API 장애)을 원문·기대·실제·원인·수정 전후로 기록한다. (`evidence/runs/20261215T143000Z_contract_final/report.md`, 실제 모델 실패도 holdout 보고서에 기록)
- [x] 모델/프롬프트 개선 후에는 평가 버전을 올리고 이전 결과를 보존한다. holdout에 반복 맞춤 튜닝하지 않는다. (개발셋 prompt-v1~v8 trial run 보존, 최종 v7 채택, holdout 1회)
- [x] `pytest`와 샌드박스 포함 네이티브 재현 명령을 실행한다. (`python -m pytest -q`, `python scripts/run_local.py --provider fixture`, `python scripts/run_eval.py --mode ...`)
- [x] 근거 인용과 답변 초안의 업무 범주 불일치를 `DRAFT_CITATION_MISMATCH`로 보류한다.
- [x] 평가 manifest에 host와 전체 검증 범위의 code_sha를 기록한다.
- [x] Docker Compose 설정 구문을 검증한다. (`docker compose config` 통과)
- [x] Docker 데몬이 있는 환경에서 컨테이너 빌드·실행을 확인한다. (`evidence/r1-compose-runtime.md`)

**통과 조건:** manifest, 사례별 JSONL, 요약 보고서, 테스트 출력이 일치함. 기준에 못 미치는 항목도 수치·원인과 함께 공개함. Docker 데몬 부재 등 미검증 경로는 미완료로 표시함.

## Phase 5 — 포트폴리오 공개

- [x] README 첫 화면에 실제 모델·실제 HTTP 도구 범위, 실행 명령, 합성 데이터 한계, 검증 결과를 적는다.
- [x] 승인 전 차단→승인→티켓 생성·조회→실패/HOLD 장면을 45~60초로 촬영하고 전체 재생 확인한다. (`docs/media/r3-demo.webm`, 57.6초, `evidence/r3-publication.md`)
- [x] GitHub Actions에 모델 없는 계약 테스트를 배치한다. 실제 모델 평가는 로컬 별도 결과로 표시한다. (`.github/workflows/ci.yml`, 원격 `pytest`·OpenSpec strict 성공: `evidence/r2-remote-ci.md`, R3 커밋 run `50500797589`)
- [ ] 공개 배포가 필요하면 인증·영속 저장·rate limit·비밀 관리·루프백 모델 접근을 재설계한 별도 OpenSpec 변경을 만든다. (R4에서 로컬 전용으로 권장 결정하여 현재 범위 밖)
- [x] 사이트 카드에는 확인한 사실만 반영한다. (`https://junwoo1206112.github.io/portfolio.html`, `evidence/r3-publication.md`)

**통과 조건:** 제3자가 링크와 명령으로 재현 가능한 범위가 명확하고, 실제 고객/운영 성과 주장이 없음.

## 우선순위 규칙

Phase 0~3이 포트폴리오 핵심이다. Phase 4의 결과가 나오기 전에는 성능 수치를 게시하지 않는다. Phase 5 공개 배포는 로컬 MVP의 필수 조건이 아니다. 마감 임박 지원서가 있다면 설계 완성보다 제출을 우선한다.

## 남은 작업 인수 계획 (2026-12-19 기준)

이 계획은 위 Phase 0~5의 미완료 항목을 실행 순서로 다시 묶은 것이다. 기존 체크박스와 아래 체크박스는 같은 작업을 가리키며, 양쪽 모두 증거를 확인한 뒤에만 완료로 바꾼다. 각 단계가 끝날 때 `docs/HANDOFF.md`에 실행 명령, 환경, 결과 경로, 실패 또는 제외 사유를 기록한다. 기능 계약 변경이 필요하면 먼저 이 변경의 spec·design·tasks를 함께 수정한다.

### 잔여 Phase R0 — OpenSpec 변경본 검증 (필수, 선행)

착수 조건: OpenSpec CLI 2.4.1을 실행할 수 있는 환경. 이번 검증은 공식 SHA-256 대조를 거친 Windows 독립 실행 바이너리로 수행했다.

- [x] `openspec validate build-customer-inquiry-agent --strict`를 현재 변경본에 실행한다. (`2.4.1`, exit 0; `docs/HANDOFF.md`)
- [x] CLI 버전, 명령, exit code, 출력·확인 시점과 검증 대상 OpenSpec 파일 SHA-256 목록을 `docs/HANDOFF.md`에 기록한다.

완료 기준: 현재 변경본의 strict 명령 exit 0과 CLI 버전이 기록됨. 이 단계는 기존 Phase 0의 미완료 체크박스를 닫는다.

### 잔여 Phase R1 — Compose 런타임 검증 (필수, Docker 환경 필요)

착수 조건: Docker 데몬이 실제 실행 중인 로컬 환경. Compose는 fixture provider 데모이며 실제 Ollama 평가 경로가 아니다.

- [x] `scripts/check_compose_runtime.py before/after` 점검기를 구현하고 네이티브 fixture HTTP·새 서비스 인스턴스 테스트로 검증한다. (`python -m pytest -q tests/test_compose_smoke.py` 통과; Compose 실행 증거와는 별개)
- [x] 같은 점검기를 실제 Compose HTTP에 대해 `before` → `docker compose restart gateway` → `after` 순서로 실행한다. (`evidence/r1-compose-runtime.md`)
- [x] `docker compose config` 후 `docker compose up --build`를 실행하고 컨테이너 health와 `http://127.0.0.1:8000/health`의 fixture provider 응답을 확인한다. health 200만으로 완료 판정하지 않는다. (`evidence/r1-compose-runtime.md`)
- [x] 합성 문의 1건으로 제안→검토→승인→티켓 생성·조회, 같은 멱등키 중복 실행을 실제 Compose HTTP에서 확인한다. 승인 전 실행과 별도 HOLD 승인 차단은 각각 409·오류 코드와 티켓 수 불변을 확인한다. 기본 토큰 사용 여부와 실행 환경을 기록한다. (`evidence/r1-compose-runtime.md`)
- [x] 컨테이너 재시작 전 문의 ID·티켓 ID·멱등키와 티켓 수를 기록한다. 재시작 후 동일 문의/티켓 조회와 같은 키 중복 표시·티켓 수 1건을 확인한다. 호스트 127.0.0.1:8000 바인딩과 8090 미게시, 종료 방법(`docker compose down`은 볼륨 보존)을 기록한다. (`evidence/r1-compose-runtime.md`)

완료 기준: 실제 빌드/실행, HTTP 흐름, loopback 노출 범위, 재시작 결과의 명시적 증거. 이 단계는 기존 Phase 4의 Docker 미완료 체크박스를 닫는다.

### 잔여 Phase R2 — 원격 CI 확인 (필수, 저장소 연결 필요)

착수 조건: GitHub 원격 저장소와 Actions 접근. 현재 작업 폴더에는 Git 메타데이터가 없을 수 있으므로 원격 실행을 로컬 통과로 대신 표시하지 않는다.

- [x] `.github/workflows/ci.yml`의 해당 커밋에서 Python 테스트와 OpenSpec CLI strict 단계가 실제로 성공했는지 확인한다. (GitHub Actions run `50481185664` 및 Node 요구 버전 보강 후 `50481477927`, `evidence/r2-remote-ci.md`)
- [x] 커밋 SHA, workflow run 링크/ID, 각 단계 결과를 `docs/HANDOFF.md`에 기록한다. 실패 시 원인과 수정 후 새 run을 남긴다. (`fffaac8c22f75547f079cd5e2b6e37352045d9c3` → `3675faa028ad180b0848cee871e6c80dc7bd9053`, `evidence/r2-remote-ci.md`)

완료 기준: 원격 Actions run에서 두 검증 단계가 모두 성공. 기존 Phase 5의 CI 배치 완료와 원격 실행 확인은 별개다.

### 잔여 Phase R3 — 시연 영상과 공개 카드 (포트폴리오 산출물)

착수 조건: R0~R2 결과를 공개 범위에 맞게 정리하고 fixture 데모/실제 모델 평가를 화면과 설명에서 구분한다.

- [x] 45~60초 영상에 승인 전 차단→제안 검토→승인→실제 loopback 샌드박스 티켓 POST/GET→HOLD 또는 장애 장면을 포함해 촬영한다. 전체 파일을 재생 확인하고 길이·파일 경로·확인 시각을 기록한다. (`evidence/r3-publication.md`, `evidence/r3-video-manifest.json`)
- [x] 사이트 카드는 README와 해당 run의 사실만 요약한다. 합성 자료·로컬 모델·샌드박스 경계, 표본 수, 낮은 실제 모델 성공률, Docker/CI 검증 범위를 명시하고 게시 위치를 기록한다. (`https://junwoo1206112.github.io/portfolio.html`, `evidence/r3-publication.md`)

완료 기준: 재생 확인된 영상과 확인 가능한 카드, 각 근거 링크. 해당 산출물을 만들지 않기로 결정하면 체크 대신 결정과 이유를 원장·인수 문서에 남긴다.

### 잔여 Phase R4 — 공개 배포 결정 (선택, 별도 변경)

착수 조건: 사용자가 공개 호스팅의 필요성과 배포 범위를 결정한다. 결정 전에는 로컬 MVP의 미완료로 취급하지 않는다.

- [ ] 공개 배포가 필요하다고 결정되면 별도 OpenSpec 변경을 만들고 인증, 영속 저장, rate limit, 비밀 관리, 모델/샌드박스 네트워크 경계, 테스트 계획을 먼저 고정한다.
- [x] 필요하지 않다면 `docs/INTERVIEW_LEDGER.md`에 로컬 전용 유지 결정을 기록하고 공개 배포 체크박스는 범위 밖으로 설명한다. (사용자가 권장 방식 선택을 위임; 2026-12-19 로컬 전용 권장, 공개 카드 유지)

P4 후속 선택(2026-12-20): 사용자는 로컬 전용 노출 방지 구현과 공개 배포 준비 검증을 선택했다. 실행 서버 배포는 여전히 범위 밖이다. 새 `guard-local-exposure` 변경의 spec·design·tasks와 증거를 따른다.

P5 후속 선택(2026-12-20): 사용자는 로컬 모델·검색 품질 개선을 선택했다. 기존 P3/Q2 공개 holdout은 후보 선정 증거로만 사용하고 새 잠긴 holdout을 평가한다. `focus-question-retrieval` 변경의 spec·design·tasks를 따른다.

완료 기준: 사람의 범위 결정과 그에 맞는 별도 설계·검증 또는 로컬 전용 결정 기록. 실고객 데이터·실무 시스템 연동은 이 단계의 묵시적 권한에 포함되지 않는다.

### 후속 품질 트랙 — 별도 OpenSpec 변경이 필요한 후보

P8.14 질문별 서버 결합 기본 off 후보는 [별도 OpenSpec](../compose-per-question-proposals/)의 사전 안전·개발 관문과 원시 증거를 따른다. 이 작업 목록의 기존 MVP 완료 체크는 후보 승급이나 제품 성공을 뜻하지 않는다.

P8.16 정확 인용 초안 기본 off 후보는 [별도 OpenSpec](../compose-exact-citation-drafts/)의 인용 재검사·개발 관문과 원시 증거를 따른다. P8.14/P8.15 개발 결과는 새 P8.16 분모에 합치지 않는다.

실제 모델 holdout의 티켓 성공 5/16, `ticket_action` 누락, 부정 조건 오판, 다중 질문 타임아웃, 과잉 인용은 해결된 항목이 아니다. 모델·프롬프트·검색·게이트를 바꾸려면 별도 변경의 spec·design·tasks에 목표 지표와 새 평가셋/버전을 먼저 기록한다. 기존 holdout을 반복 튜닝에 사용하지 않고 개발셋 비교와 새 고정 평가를 구분한다. 단순 교차검토나 기존 22/22 계약 결과를 실제 모델 품질 개선으로 표시하지 않는다.

P11.4 지원 상태·명령·미지원 인용의 독립 진단은 [별도 OpenSpec](../diagnose-p11-component-interactions/)의 결과 전 자료 잠금·안전/진단 관문을 따른다. 기본 MVP 완료 체크와 후보 승급에 합산하지 않는다.

P11.5 독립 action 원인 확인은 [별도 OpenSpec](../confirm-p11-action-cause/)의 새 자료·기본 off v5 진단·실제 모델 반복·안전/의미 관문을 따른다. P11.4 개발 결과를 사후 목표로 바꾸거나 P12 승급 분모로 재사용하지 않는다.

- [x] 첫 품질 변경 `openspec/changes/hold-missing-ticket-action/`: 모든 질문이 `SUPPORTED`인데 명령이 없는 제안은 PASS가 아니라 HOLD로 기록한다. 결정론적 HTTP 경계와 별도 실제 모델 개발셋 관찰을 `evidence/`에 남긴다. 이 변경으로 모델 티켓 성공률이 개선됐다고 주장하지 않는다. (`evidence/q1-proposal-integrity.md`)
- [x] 두 번째 품질 변경 `openspec/changes/retry-missing-action-proposal/`: 유일한 `NO_TICKET_ACTION`에만 전체 제안을 1회 다시 요청하고 새 합성 holdout에서 off/on을 짝 비교한다. 6/32→6/32, p95 기준 미달이므로 기본 off를 유지한다. (`evidence/q2-reproposal-evaluation.md`)
