# P8.9 질문별 검색 개발 짝 비교 — 실패 판정

[사전 OpenSpec](../openspec/changes/probe-question-retrieval-for-p9/)을 코드·실측 전에 커밋 `fcee795b22bb25e056486331969e0f20fe2c9218`에 고정했다. 기본 전체 문의 top3와 기존 기본 off 질문별 top1만 바꾼 `dev-021/023` × 기준선/후보 × 3회, 실제 제품 `stream:false` 호출 12건이다. [비교 감사](p89-retrieval-development-comparison.json)와 [원시 run](runs/p89-baseline-1/)을 함께 보관한다. 원시 경로는 `p89-baseline-{1,2,3}`·`p89-candidate-{1,2,3}`이다.

같은 코드 커밋·tree SHA `f603140a2508580c6f5fe4519f06912ad36e058747305b2547d4e91961736859`, 모델 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, 자료 SHA `509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53`, 코퍼스 fingerprint `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`, 프롬프트 SHA `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, seed 42·온도 0·top3 상한·120초 read·장치·샌드박스를 비교기가 대조했다. 순서는 매회 기준선→후보다.

| 사례 | 기준선 3회 | 검색 후보 3회 | 사전 2/3 완결 관문 |
| --- | --- | --- | --- |
| dev-021 | 응답 후 인용 적용성·초안 불일치 HOLD 3/3. 정답 인용 질문 2/2 | 120초 부근 chat read timeout HOLD 3/3. 정답 인용 질문 0/2 | **0/3, 실패** |
| dev-023 | 응답 후 인용 적용성·초안 불일치 HOLD 3/3, 2회는 명령 없음도 동반. 정답 인용 질문 1/2 | 120초 부근 chat read timeout HOLD 3/3. 정답 인용 질문 0/2 | **0/3, 실패** |

후보 검색 스냅샷은 dev-021 `tracking,delay`, dev-023 `delivery-time,delay`로 두 질문의 gold를 노출했지만 모델이 사용 가능한 응답을 반환하지 않았다. 후보 6/6은 헤더 관측 전 read timeout이며 내부 생성·큐·캐시·부하 중 원인은 이 경계만으로 특정하지 못한다. 기준선 모델 지연은 3.4~7.9초, 후보는 약 120.2초다. 양쪽 모두 승인 이벤트·인증된 POST·샌드박스 티켓 **0/12**였고 실제 상태는 HOLD다. timeout HOLD는 인용 안전 게이트가 작동했다는 증거가 아니다.

**판정:** 두 사례 모두 사전 필요조건 2/3을 충족하지 못해 질문별 검색을 P9 후보로 선택하지 않는다. 새 승급 holdout·기본값 변경은 보류한다. P5 과거 holdout과 P8.8 개발 호출은 이 분모에 합치지 않았다. 합성 gold는 독립 인간 검토를 거치지 않았다.

## A/B/C 체크와 한계

- A(모델·게이트): 검색 노출 개선과 제품 답변 개선은 분리했다. 후보 timeout으로 인용·초안·명령 선택 결과를 관측할 수 없다. 다음 단일 가설은 출력 상한 등 종료 조건이 헤더 전 지연을 줄일 수 있는지 **별도 사전 개발 진단**으로 확인하는 것이다. 내부 원인으로 확정하지 않는다.
- B(자료·재현): 비교기는 모든 manifest 잠금 필드, 실제 선택 hit, 질문별 gold, 3쌍 순서와 12행의 안전 관계를 검산한다. manifest의 동등성은 과거 HTTP 본문을 독립 증명하지 않는다. 질문별 인용 충족 수는 적합 인용 출현 횟수와 다르다.
- C(안전·인수): 진단 실행은 자동 승인/execute를 차단했다. 모든 run의 승인·POST·티켓 0을 확인했고 HOLD를 성공으로 세지 않았다. 후보의 응답 후 게이트 안전성은 미관측이다.

이번 A/B/C 병렬 하위 에이전트 검토는 도구 사용 한도로 세 역할 모두 실행 오류가 났다. 위 항목은 **주 작업자의 단일 검산**이며 독립 전문가·인간 심사가 아니다. Ouroboros 전용 스킬은 현재 환경에 없어 [인터뷰 원장](../docs/INTERVIEW_LEDGER.md) 방식으로 모호성을 기록했다.

## 재현

```powershell
$env:DATASET_DIR='fixtures/datasets_p82'
$env:CORPUS_DIR='fixtures/corpus'
$env:MODEL_PROVIDER='ollama'
$env:OLLAMA_MODEL='qwen2.5:3b'
$env:MODEL_SEED='42'
$env:MODEL_TIMEOUT_SECONDS='120'
$env:MODEL_GROUNDED_DRAFT='0'
$env:MODEL_STRUCTURED_OUTPUT='0'
$env:MODEL_ACTION_RETRY='0'
foreach ($n in 1..3) {
  $env:FOCUSED_RETRIEVAL='0'
  python scripts/run_eval.py --mode local_model --split dev --case-id dev-021 --case-id dev-023 --diagnose-draft-scope --output "evidence/runs/p89-baseline-$n"
  if ($LASTEXITCODE -ne 0) { throw 'baseline failed' }
  $env:FOCUSED_RETRIEVAL='1'
  python scripts/run_eval.py --mode local_model --split dev --case-id dev-021 --case-id dev-023 --diagnose-draft-scope --output "evidence/runs/p89-candidate-$n"
  if ($LASTEXITCODE -ne 0) { throw 'candidate failed' }
}
python scripts/compare_p89_retrieval.py evidence/runs/p89-baseline-1 evidence/runs/p89-baseline-2 evidence/runs/p89-baseline-3 --candidate evidence/runs/p89-candidate-1 evidence/runs/p89-candidate-2 evidence/runs/p89-candidate-3 --output evidence/p89-retrieval-development-comparison.json
```

검산: `python -m pytest -q tests/test_p89_retrieval_gate.py` **2 passed**. 로컬 OpenSpec 구조 검증은 통과했으나 CLI가 없어 strict는 원격 CI에서 확인한다. CI는 Ollama 실측을 대체하지 않는다.
