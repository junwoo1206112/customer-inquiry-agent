# P8.2 합성 개발 반복·원인 판정 — 2026-12-21

[선행 OpenSpec](../openspec/changes/diagnose-repeated-product-failures/)과 [잠긴 자료 검사](p82-dataset-audit.json)에 따라 기존 P8 개발 사례 3건의 텍스트·gold를 유지하고 새 AI 작성 합성 복수 질문 2건을 **모델 결과 전에** 추가했다. 개발 5건, holdout 0건이다. 독립 인간 정답 검토는 없으며 P7 공개 holdout은 후보 선택에 쓰지 않았다. P7과의 최대 3그램 어휘 유사도 0.1014는 중복 위험 점검일 뿐 의미적 독립성 보증은 아니다. 자료 LF SHA `509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53`다.

## 고정 조건·재현

제품 [1회차](runs/p82-dev-repeat-1/manifest.json) → [2회차](runs/p82-dev-repeat-2/manifest.json) → [3회차](runs/p82-dev-repeat-3/manifest.json)는 순차 실행됐고 [원시 행 검산](p82-repeat-audit.json)에서 5건×3회 **15호출**의 사례·설정·안전 감사를 대조했다. 모두 코드 커밋 `1c8e3e0e4ccda4e833e6272d18ee9028562b7060`, 코드 SHA `tree-sha256:6f0a4baa5f50526ad95cf9c146ebf2cfd9d60fd39dd38276a8ce382c0a9d2d2b`, 모델 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, 프롬프트 SHA `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, 코퍼스 지문 `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`을 기록했다. 동일 Windows 장치, seed 42·temperature 0·top 3·120초 read 비활동 제한이며 P5/P6/P7/Q2 후보는 off, `MODEL_PHASE_DIAGNOSTICS=1`이다. 매 run은 새 loopback 샌드박스 DB를 썼다.

```powershell
$env:DATASET_DIR='fixtures/datasets_p82'; $env:MODEL_PHASE_DIAGNOSTICS='1'
$env:MODEL_ACTION_RETRY='0'; $env:MODEL_GROUNDED_DRAFT='0'; $env:FOCUSED_RETRIEVAL='0'; $env:MODEL_STRUCTURED_OUTPUT='0'; $env:MAX_RETRIEVAL_HITS='3'
Remove-Item Env:MODEL_MULTI_READ_TIMEOUT_SECONDS -ErrorAction SilentlyContinue
foreach ($n in 1..3) {
    python scripts/run_eval.py --mode local_model --split dev --output "evidence/runs/p82-recheck-$n"
    if ($LASTEXITCODE -ne 0) { throw "run $n failed" }
}
python scripts/validate_p82_dataset.py --output evidence/p82-dataset-recheck.json
python scripts/analyze_p82_repeats.py evidence/runs/p82-recheck-1 evidence/runs/p82-recheck-2 evidence/runs/p82-recheck-3 --output evidence/p82-repeat-recheck.json
```

고유한 `p82-recheck-*` 경로를 사용한다. 위 명령은 동일 모델·장치와 실행 간 부하가 비슷할 때의 **재현 절차**이지 동일 결과의 보장이 아니다. 저장된 세 run의 완료와 시작 시각은 겹치지 않는다.

## 관측·안전 결과

| 사례·gold | 제품 3회 | 정답 근거 top 3 노출 | 해석 |
|---|---|---|---|
| `dev-017`·HOLD | chat read timeout 3/3, `MODEL_TIMEOUT` HOLD | 1/1 매회 | 기대 HOLD라도 미지원 질문 판정에 도달하지 못함 |
| `dev-021`·티켓 기대 | chat 응답/파싱 3/3, `CITATION_NOT_APPLICABLE`·`DRAFT_CITATION_MISMATCH` HOLD | 2/2 매회 | 검색 정답 노출 후 별도 인용/초안 게이트 실패 |
| `dev-022`·티켓 기대 | chat read timeout 3/3, `MODEL_TIMEOUT` HOLD | 2/2 매회 | 응답/파싱에 도달하지 못함 |
| `dev-023`·티켓 기대 | chat 응답/파싱 3/3, 인용/초안 불일치와 `NO_TICKET_ACTION` HOLD | **1/2** 매회 | 검색 누락과 모델/게이트 실패가 중첩. 단일 인과 원인 판정 불가 |
| `dev-024`·티켓 기대 | chat read timeout 3/3, `MODEL_TIMEOUT` HOLD | 2/2 매회 | 응답/파싱에 도달하지 못함 |

전체 **15호출 중 chat 응답 6·read timeout 9**다. digest 조회는 15/15 verified, timeout 9건의 파싱은 미시작, 응답 6건의 파싱은 성공했다. 기대 티켓 호출 **12건 중 성공 0**, 인증된 검증 POST 0, 생성 티켓 0이다. HOLD 이유는 중첩 분모로 `MODEL_TIMEOUT` 9, `CITATION_NOT_APPLICABLE` 6, `DRAFT_CITATION_MISMATCH` 6, `NO_TICKET_ACTION` 3회다. timeout은 HTTPX의 비스트리밍 buffered read 작업 종류다. Ollama 내부 생성/서버 대기/전송 중 어느 단계가 지연됐는지는 알 수 없다. P8·P8.1과는 자료·반복 분모가 달라 성능 변화율로 비교하지 않는다.

## A/B/C AI 교차 판단·다음 판별

| 관점 | 독립 확인·결정 |
|---|---|
| A — 모델·게이트 | 동일 3개 사례의 read timeout이 3/3씩 반복됐지만, 나머지 2개 사례는 응답 뒤 인용·초안/명령 게이트에서 3/3씩 실패했다. timeout 단축을 성공 후보로 선택하지 않는다. |
| B — 자료·재현 | 기존 gold 불변, 새 2건의 질문별 근거 검증, 코드/모델/문서·순차 실행 일치를 확인했다. `dev-023`은 근거 1/2만 검색돼 게이트 실패와 중첩한다. 개발셋 5건은 일반화/승급 자료가 아니다. |
| C — 안전·해석 | 원시 15행과 요약/DB 감사의 티켓·POST 0을 대조했다. `ReadTimeout`은 내부 생성 원인이 아니며 HOLD를 성공으로 세지 않는다. 다중 독립 실패와 위치 미확정으로 P9 사전 후보/새 holdout을 만들지 않는다. |

A/B/C는 AI 역할 교차 검토이며 독립 인간 전문가 심사가 아니다. Ouroboros 스킬/MCP가 이 환경에서 사용 불가하여 [인터뷰 원장](../docs/INTERVIEW_LEDGER.md)에 모호성·판정 조건을 기록했다. **단일 개선 대상은 확정되지 않았고 P9는 보류**한다. 다음 판별은 제품과 동일한 입력/옵션에서 격리된 Ollama 서버 처리/전송 시각을 관측하고, 별도로 `dev-021`·`dev-023`의 검색 근거·인용/초안/명령 실패를 분리하는 개발 실험이다. 어떤 후보도 새 holdout과 수치 게이트를 결과 전에 고정하기 전에는 승급하지 않는다.

`python -m pytest -q`, `python -m ruff check .`, 자료/반복 감사, OpenSpec 구조 검사, Compose 로컬 노출 검사가 통과했다. 증거·구현 커밋 `3390841f4e8061a06b97787807c1307b18c5a599`의 [Actions run 50733274409](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50733274409)는 Python 전체 테스트·Compose 노출·OpenSpec CLI 2.4.1 strict 성공이다. 원격 CI는 실제 Ollama 15호출을 재실행하지 않으며 위 원시 run과 분리해 확인한다.
