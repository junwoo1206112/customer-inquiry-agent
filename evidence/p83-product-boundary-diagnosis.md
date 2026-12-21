# P8.3 제품 HTTP 경계와 게이트 분리 진단

## 사전 계약·환경

- [P8.3 OpenSpec](../openspec/changes/discriminate-product-http-and-gates/)에서 기본 off `MODEL_HTTP_BOUNDARY_DIAGNOSTICS`와 관측 한계를 코드 실행 전에 고정했다.
- 제품 코드 커밋 `13709786e1aba918488d2d59994793ffc65b7c05`, run의 `code_sha=tree-sha256:e4d0d38173275dc59dd55ee7487535044676e4718194925457b8144126bed6ed`.
- 잠긴 P8.2 합성 개발 자료 SHA `509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53`, 모델 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, prompt `prompt-v7`, seed 42, temperature 0, 전체 문의 top 3, 기존 120초 read 제한. 상세 장치·시간·코퍼스 지문은 각 manifest에 보존했다.
- 두 제품 run은 순차 실행했다. 첫 run은 2026-12-21 12:09:01–12:09:22 UTC, 둘째는 12:09:42–12:13:42 UTC다. 기존 P8.2 run의 3회 반복을 이번 단회 관측으로 바꾸어 표시하지 않는다.

## 제품 호출 관측

| 사례 | HTTP 헤더 | chat 결과 | 제안 결과 | 승인·POST·티켓 |
|---|---:|---|---|---:|
| `dev-022` | 12,996.46 ms에 관측 | 응답·파싱 완료 | `SCHEMA_INVALID` HOLD | 0·0·0 |
| `dev-021` | 3,367.25 ms에 관측 | 응답·파싱 완료 | `CITATION_NOT_APPLICABLE`, `DRAFT_CITATION_MISMATCH` HOLD | 0·0·0 |
| `dev-023` | 3,321.40 ms에 관측 | 응답·파싱 완료 | 위 인용·초안 HOLD | 0·0·0 |
| `dev-017` | 관측 안 됨 | read timeout, 약 120초 | `MODEL_TIMEOUT` HOLD | 0·0·0 |
| `dev-024` | 관측 안 됨 | read timeout, 약 120초 | `MODEL_TIMEOUT` HOLD | 0·0·0 |

원시 자료: [첫 run manifest](runs/p83-dev-boundary-observation/manifest.json)·[사례 행](runs/p83-dev-boundary-observation/cases.jsonl)·[요약](runs/p83-dev-boundary-observation/summary.json), [둘째 run manifest](runs/p83-dev-timeout-followup/manifest.json)·[사례 행](runs/p83-dev-timeout-followup/cases.jsonl)·[요약](runs/p83-dev-timeout-followup/summary.json). [첫 안전/단계 검산](p83-boundary-run-audit.json)과 [둘째 검산](p83-timeout-run-audit.json)은 각각 3/3 응답·2/2 read timeout, 안전 관계 검증 true다.

P8.2에서는 `dev-022`가 3/3 timeout이었지만 이번에는 응답 후 스키마 HOLD였다. `dev-017`·`dev-024`는 과거 3/3과 이번 1/1에서 timeout을 다시 보였다. 이번 헤더 미관측은 HTTPX response hook 전에 read timeout이 발생했다는 경계 증거다. 서버 큐·프롬프트 평가·생성·전송 중 위치를 판별하지 못한다. 헤더 후 body timeout은 합성 주입 테스트에서만 확인했고 실제 Ollama run에서는 발생하지 않았다.

## 검색·게이트 별도 검산

[잠긴 P8.2 원시 3회 재검산](p83-gate-retrieval-audit.json)은 `dev-021` 질문별 gold 순위 1·2, top 3 노출 2/2인데도 매회 적용 불가 인용과 초안 게이트 HOLD를 확인했다. `dev-023`은 gold 순위 1·5, top 3 노출 1/2이고 매회 적용 불가 인용·초안·명령 부재 게이트가 중첩됐다. 순위는 현재 코퍼스 검색을 오프라인 재실행한 값이며 P8.2 저장된 retrieval snapshot과 일치한다. 저장된 행에는 초안 세부 문자열과 ticket_action 본문이 없으므로 그 세부 원인은 `unknown_from_saved_row`로 남겼다. 검색 근거 누락이 다른 게이트 실패를 일으켰다고 단정하지 않는다.

## 검증·판정

`python -m pytest -q tests/test_p81_model_phases.py tests/test_p83_http_boundary.py` 23 통과. 전체 `python -m pytest -q` 통과(환경 skip 1). `python scripts/validate_openspec.py` 구조 검증 성공, 로컬 PC에 OpenSpec CLI가 없어 strict는 원격 CI에서 확인한다. 재현 명령:

구현 커밋 `1370978`의 [Actions run 50798197742](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50798197742)는 Python 테스트·Compose 로컬 노출 검사·OpenSpec CLI 2.4.1 strict 모두 성공했다. 실제 Ollama 호출은 CI가 아닌 위 로컬 원시 run에서 수행했다.

```powershell
python scripts/audit_p83_gate_retrieval.py evidence/runs/p82-dev-repeat-1 evidence/runs/p82-dev-repeat-2 evidence/runs/p82-dev-repeat-3 --output evidence/p83-gate-retrieval-audit.json
$env:DATASET_DIR='C:\AI\customer-inquiry-agent\fixtures\datasets_p82'
$env:MODEL_PHASE_DIAGNOSTICS='1'
$env:MODEL_HTTP_BOUNDARY_DIAGNOSTICS='1'
python scripts/run_eval.py --mode local_model --split dev --case-id dev-022 --case-id dev-021 --case-id dev-023 --output evidence/runs/p83-dev-boundary-observation
python scripts/run_eval.py --mode local_model --split dev --case-id dev-017 --case-id dev-024 --output evidence/runs/p83-dev-timeout-followup
python scripts/validate_p81_run.py evidence/runs/p83-dev-boundary-observation --output evidence/p83-boundary-run-audit.json
python scripts/validate_p81_run.py evidence/runs/p83-dev-timeout-followup --output evidence/p83-timeout-run-audit.json
```

**A/B/C AI 교차 판정:** A(HTTP·모델)는 헤더 전후 구분이 검증됐지만 내부 서버 단계는 미확정으로 판정했다. B(자료·재현)는 `dev-021`의 완전한 gold 노출과 게이트 실패, `dev-023`의 부분 노출·중첩 실패, `dev-022`의 run 간 변동을 독립 관측값으로 판정했다. C(안전·인수)는 새 5/5 HOLD, 승인/POST/티켓 0과 원시 안전 검산을 확인하고 이를 품질 성공으로 세지 않았다. 이는 AI 역할 검토이며 독립 인간 전문가·정답 검토가 아니다. **단일 원인 미확정이므로 P9 후보, 새 holdout, 기본값 승급은 보류한다.** 다음 판별 단계는 민감 원문을 저장하지 않는 Ollama 서버 수락/완료 시각과 동일 제품 호출의 연계를 설계한 뒤 검증해야 한다. 공개 실행 서버는 별도 결정까지 보류한다.
