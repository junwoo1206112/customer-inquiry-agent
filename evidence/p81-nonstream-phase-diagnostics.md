# P8.1 제품 비스트리밍 호출 단계 계측 — 2026-12-21

## 계약과 재현

[OpenSpec](../openspec/changes/instrument-local-model-phases/)에 따라 `MODEL_PHASE_DIAGNOSTICS=1`일 때만 `stream:false` Ollama 호출의 digest 조회, chat 응답, 파싱 경계의 허용 목록 메타데이터를 `PROPOSAL_CREATED.model_attempts[]`와 평가 원시 행에 남긴다. 기본값은 off다. 프롬프트·문의·문서·모델 응답·토큰·URL·예외 문자열은 진단 필드에 없다. HTTPX timeout 종류는 실패한 **HTTP 작업**이지 Ollama 내부 생성 단계가 아니다. 기존 HOLD·승인·loopback 티켓 경계는 유지했다.

```powershell
$env:DATASET_DIR='fixtures/datasets_p8'
$env:MODEL_PHASE_DIAGNOSTICS='1'
$env:MODEL_ACTION_RETRY='0'; $env:MODEL_GROUNDED_DRAFT='0'; $env:FOCUSED_RETRIEVAL='0'; $env:MODEL_STRUCTURED_OUTPUT='0'; $env:MAX_RETRIEVAL_HITS='3'
Remove-Item Env:MODEL_MULTI_READ_TIMEOUT_SECONDS -ErrorAction SilentlyContinue
python scripts/run_eval.py --mode local_model --split dev --case-id dev-017 --case-id dev-021 --case-id dev-022 --output evidence/runs/p81-dev-phase-observation
python scripts/validate_p81_run.py evidence/runs/p81-dev-phase-observation --output evidence/p81-phase-audit.json
```

[원시 run](runs/p81-dev-phase-observation/manifest.json)과 [기계 감사](p81-phase-audit.json)는 3개 합성 개발 사례의 단회 실행이다. 고정 실행 코드 커밋 `1f32ff218481e7ea5fa6b881215ef763eee1604c`, 코드 SHA `tree-sha256:3225d5227fb38597fe197c06e718aba60d94590d9fd0124aba9332e17aa6d605`, 개발셋 SHA `fe1db4f00a84003fbe61da2a355d8b74280f227a62bffa01856d11f770a3baa0`, 모델 digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`다. 프롬프트 SHA `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, 코퍼스 지문 `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`, seed 42·temperature 0·top 3, read 제한 120초다. 장치·시각은 manifest에 있다.

| 사례 | digest | chat | parse·서버 결과 |
|---|---|---|---|
| `dev-017` | verified 171.43ms | read timeout 120009.88ms | 미시작, `MODEL_TIMEOUT` HOLD |
| `dev-021` | verified 338.33ms | response 3597.26ms | ok 0.11ms, `CITATION_NOT_APPLICABLE`·`DRAFT_CITATION_MISMATCH` HOLD |
| `dev-022` | verified 331.14ms | read timeout 120006.74ms | 미시작, `MODEL_TIMEOUT` HOLD |

제품 경로 **3호출 중 chat read timeout 2, 응답 후 게이트 HOLD 1, 티켓 0, 인증된 검증 POST 0**이다. 타임아웃 두 건에서 `/api/tags`는 성공했고 `/api/chat`의 buffered 응답을 기다리는 중 HTTPX read timeout이 발생했다. 서버 내부 생성, 서버 대기, 전송 중 어느 부분이 지연됐는지는 판정할 수 없다. P8의 4/6과는 코드·반복 분모가 달라 변화율로 비교하지 않는다. 이 결과는 모델 성공이나 P9 후보 승인 증거가 아니다.

## 교차 검토·검증

| AI 관점 | 확인·조치 |
|---|---|
| A — 모델·게이트 | 실제 run에서 타임아웃 2건과 응답 후 인용/초안 게이트 HOLD 1건이 분리됐다. P8.2에서 반복하고 단일 개선 원인은 보류한다. |
| B — 호출·재현 | `httpx.Client.post`는 `stream:false` 응답을 버퍼링하므로 read timeout을 모델 첫 토큰 시점으로 해석할 수 없다. digest 실패는 기존처럼 `unverified`로 계속 진행하며 별도 계측한다. |
| C — 안전·증거 | 가짜 HTTP의 connect/write/read/pool·digest/응답/파싱 실패, 원문 없는 allowlist, HOLD 승인 409·샌드박스 POST 0을 테스트했다. 진단 외 필드를 넣은 원시 행은 감사에서 거부된다. |

A/B/C는 AI 역할 교차 검토이며 독립 인간 전문가 심사가 아니다. 이 환경에서 Ouroboros 인터뷰 스킬/MCP는 사용할 수 없어 [인터뷰 원장](../docs/INTERVIEW_LEDGER.md)의 모호성·판정 방식을 적용했다. `python -m pytest -q`, `python -m ruff check .`, `python scripts/validate_p81_run.py ...`, `git diff --check`가 통과했다. 계측 코드 커밋의 [Actions run 50728209420](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50728209420)과 증거·문서 커밋 `1caa2de06c290912514f86525531e67ace201711`의 [Actions run 50729505492](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50729505492)는 모두 Python·Compose·OpenSpec CLI 2.4.1 strict 성공이다. 원격 CI는 실제 Ollama 실행을 대신하지 않는다.

다음 [P8.2](../docs/NEXT_PHASES.md)는 새 개발 사례를 결과 전 잠그고 동일 조건에서 최소 3회씩 반복해 단계·게이트 실패의 재현성을 판정한다. 내부 원인이 혼재·미확정이면 P9는 계속 보류한다.
