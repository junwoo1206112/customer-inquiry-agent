# P8.6 게이트 반사실 개발 진단 — 2026-12-21

## 사전 고정과 범위

[OpenSpec](../openspec/changes/diagnose-gate-counterfactuals/)에서 dev-021/023, 각 3회, 제품 `stream:false` 실제 Ollama 제안, 동일 제안의 메모리 내 세 통제(`citation_pruned`, `neutral_draft`, `both`), 원본 게이트 재평가 일치 확인, 원문 없는 저장, 승인·실행 금지를 결과 전에 정했다. 이는 **개발용 게이트 상호작용 진단**이다. 중립 초안 `안내`는 답변이 아니고, 가상 PASS는 정답·제품 성공·승인·티켓이 아니다. A/B/C 개선 후의 [기계 감사](p86-reviewed-gate-counterfactual-audit.json)와 [원시 run 1](runs/p86-reviewed-repeat-1/)·[2](runs/p86-reviewed-repeat-2/)·[3](runs/p86-reviewed-repeat-3/)이 아래 수치의 원본이다. 개선 전 [첫 감사](p86-gate-counterfactual-audit.json)와 [첫 원시 run](runs/p86-dev-repeat-1/) 1·[2](runs/p86-dev-repeat-2/)·[3](runs/p86-dev-repeat-3/)은 별도 6호출의 개발 이력이며 아래 분모에 합치지 않는다.

고정 코드 커밋 `6adc9da7ce295e301cca04f60cbeed41de935772`, 코드 tree SHA `a9851e0696354752aabf6d9e82f0b02fe5301162e54fd57f1702e3f0b14692cd`, 자료 SHA `509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53`, 코퍼스 fingerprint `2412e24dc7c66bd3bbf48d33dcb2b7d1858dfad19f33b00a41608`, 프롬프트 SHA `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, 모델 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`다. Windows 11 로컬 호스트, Ollama 0.40.25, seed 42, 온도 0, 기본 top3·검색/출력 옵션 off, 비스트리밍 read 120초, loopback 샌드박스다. 각 run manifest가 정확한 장치·시각·옵션을 보존한다. 코드 tree SHA는 app·scripts·tests·fixtures·openspec·docs 등 포함 경로의 해시이고 Git SHA는 커밋 ID로 서로 다르다. 재현 시 해당 커밋을 체크아웃해 두 값을 대조한다.

## 실제 제품과 통제 결과

| 사례·분모 | 원래 제품 | 인용만 제거 | 초안만 중립화 | 둘 다 | 질문별 정답 근거 일치 |
| --- | --- | --- | --- | --- | --- |
| dev-021, 3/3 | `CITATION_NOT_APPLICABLE` + `DRAFT_CITATION_MISMATCH` HOLD | 초안 HOLD 3/3 | 인용 HOLD 3/3 | 가상 PASS 3/3 | 1/1 + 1/1, 세 반복 동일 |
| dev-023, 3/3 | 위 두 사유 HOLD | 초안 HOLD 3/3 | 인용 HOLD 3/3 | 가상 PASS 3/3 | 첫 질문에 동일 정답 근거 출현 2회, 두 번째 0회, 세 반복 동일 |

각 호출에서 무효 인용 1개만 제거했다. 원래 제안은 6/6 HOLD, 모델 ticket_action 존재 6/6, 자동 승인·인증 POST·티켓 0/6이었다. `dev-021`은 질문별 gold가 top3에 전부 노출된 상태에서도 두 게이트 사유가 발생했다. `dev-023`의 두 번째 질문 gold는 검색 top3에 없고 모델 선택 인용도 gold와 맞지 않는다. 조합 통제의 PASS는 이 의미적 오류를 검출하지 못한다. 게이트 적용성, 질문 gold, 답변 완결성을 분리해야 한다.

## 판정과 한계

**A — 모델/게이트:** 한 요소만 통제하면 다른 HOLD가 남는다는 6/6 재평가를 확인했다. 조합 PASS는 게이트 규칙의 상호작용만 뜻하며 인용 제거+빈약한 초안이 실제 답변 후보라는 뜻이 아니다. 무효 인용과 민감 주장 초안을 모델이 왜 생성했는지는 미확정이다.

**B — 자료/재현:** dev-021과 dev-023을 같은 고정 조건으로 3회씩, 총 6회 실행했다. 검색·질문 gold·모델 인용 결과를 원시 행에서 검산했다. `dev-023`의 부분 검색 누락은 인용·초안 실패와 중첩한다. 자체 합성 gold에는 독립 인간 검토가 없다.

**C — 안전/인수:** 진단 변형은 메모리 게이트 재평가만 하며 원래 제품 승인도 진단 실행에서 중단한다. 감사에서 승인·인증 POST·티켓 모두 0이다. 저장된 통제 결과는 상태·고정 코드·제거 개수뿐이며 초안·인용문·모델 출력·비밀을 포함하지 않는다. 기존 일반 평가/제품 승인 경로는 변경되지 않았다.

A/B/C는 AI 역할의 교차 검토이며 독립 인간 전문가 심사가 아니다. 인용 적합성 점수는 **적합 인용 출현 횟수/전체 인용 출현 횟수**이며 질문 충족 수가 아니다. 저장된 원시 결과로 통제 게이트를 독립 재실행할 수는 없다. 재평가 정확성은 실행 중 baseline 일치 중단과 결정론적 반례 테스트에 의존한다. 서버 내부 timeout 원인, 모델의 출력 선택 원인, 실제 답변 품질 개선 대상이 여전히 미확정이다. 그러므로 [P9 후보·새 승급 holdout·기본값 변경은 보류](p9-candidate-decision.md)한다. 다음 원인 진단은 실제 정답 초안을 유지하는 단일 개입을 사전 고정해야 한다. 중립 초안 통제를 후보로 승격하지 않는다.

## 재현

저장소 루트에서 실행한다. 원시 경로는 덮어쓰지 않고 새 경로를 사용한다.

```powershell
$env:PYTHONUTF8='1'
$env:DATASET_DIR='C:\AI\customer-inquiry-agent\fixtures\datasets_p82'
$env:CORPUS_DIR='C:\AI\customer-inquiry-agent\fixtures\corpus'
$env:OLLAMA_URL='http://127.0.0.1:11434'
$env:OLLAMA_MODEL='qwen2.5:3b'
$env:MODEL_SEED='42'
$env:MODEL_TIMEOUT_SECONDS='120'
$env:MODEL_MULTI_READ_TIMEOUT_SECONDS='0'
$env:MODEL_PHASE_DIAGNOSTICS='1'
$env:MODEL_HTTP_BOUNDARY_DIAGNOSTICS='1'
$env:FOCUSED_RETRIEVAL='0'
$env:MODEL_STRUCTURED_OUTPUT='0'
$env:MODEL_GROUNDED_DRAFT='0'
$env:MODEL_ACTION_RETRY='0'
foreach ($n in 1..3) {
  python scripts/run_eval.py --mode local_model --split dev --case-id dev-021 --case-id dev-023 --diagnose-gate-counterfactuals --output "evidence/runs/p86-reviewed-repeat-$n"
  if ($LASTEXITCODE -ne 0) { throw "product run failed" }
}
python scripts/analyze_p86_counterfactuals.py evidence/runs/p86-reviewed-repeat-1 evidence/runs/p86-reviewed-repeat-2 evidence/runs/p86-reviewed-repeat-3 --output evidence/p86-reviewed-gate-counterfactual-audit.json
python -m pytest -q
```

로컬 `python -m pytest -q`, `python scripts/check_local_exposure.py` 통과. [Actions 50813129971](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50813129971)의 Python·Compose 로컬 노출·OpenSpec CLI 2.4.1 strict 단계가 모두 성공했다. 실제 Ollama 평가는 로컬 실행이며 CI의 대체물이 아니다.
