# P8.5 검색·모델·게이트 실패 분리

## 사전 계약·실행 조건

[P8.5 OpenSpec](../openspec/changes/separate-retrieval-gate-failures/)에서 평가 전용 고정 메타데이터, 합성 게이트 반례, 잠긴 개발 두 사례×3회 반복을 결과 전에 고정했다. 제품 게이트·승인·도구 요청은 바꾸지 않았다. 코드 커밋 2fcb1abd60c8e78800d3f6eae01ee65b65eda77a와 code SHA tree-sha256:9185a7501359f14cb6e4c1c77e6622e61c72206735b1503b86bc0bd13f12a8d8, 자료 SHA 509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53, 모델 digest 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b, prompt/corpus·seed/온도·기본 top 3·120초 제한을 고정했다. dev-021→dev-023을 2026-12-21 12:43:05–12:43:35 UTC 동안 3회 순차 실행했다. [3개 원시 run](runs/p85-dev-repeat-1/)과 [분리 감사](p85-gate-separation-audit.json)에 manifest·사례 행·안전 관계를 보존했다.

## 결정론적 게이트 반례

같은 합성 배송 질문에서 추적 근거와 일치하는 제안은 PASS였다. 유효 인용을 유지한 채 적용 불가 회원 탈퇴 근거만 추가하면 CITATION_NOT_APPLICABLE만으로 HOLD, 초안에 근거 없는 내일 배송 문장만 추가하면 DRAFT_CITATION_MISMATCH만으로 HOLD, 티켓 명령만 제거하면 NO_TICKET_ACTION만으로 HOLD됐다. 적용 가능한 배송 지연 인용은 게이트가 PASS시켰지만 해당 질문의 tracking gold와는 달라 질문별 gold 적합성은 0/1이었다. 따라서 게이트 유효성과 질문별 의미 정답은 구분된다. [합성 반례 테스트](../tests/test_p85_gate_diagnosis.py)는 게이트의 일반적 의미 정확성이나 실제 모델 성공률을 입증하지 않는다.

## 실제 모델 개발 반복

| 사례 | 검색 gold top 3 | 모델 인용·초안·명령 | 제품 결과 |
|---|---|---|---|
| dev-021 | 질문별 2/2, 3회 동일 | 매회 적용 불가 account-withdraw 인용, 질문마다 sensitive_claim 초안 불일치. 명령 존재 3/3 | 응답 3/3, CITATION_NOT_APPLICABLE·DRAFT_CITATION_MISMATCH HOLD 3/3 |
| dev-023 | 질문별 1/2, 3회 동일. 두 번째 gold delay는 전체 순위 5위 | 매회 적용 불가 ticket-scope 인용, 두 번째 질문에는 gold 아닌 유효 인용, 질문마다 sensitive_claim 초안 불일치. 명령 존재 3/3 | 응답 3/3, 동일 두 게이트 이유 HOLD 3/3 |

여섯 호출 모두 모델 응답·파싱 완료, HOLD, 승인 이벤트 0·인증 POST 0·티켓 0이었다. 명령 존재는 이번 신규 평가 필드에서 직접 관측했다. P8.2의 과거 dev-023 3/3에는 NO_TICKET_ACTION 이유가 있었으나 그 저장 행에 명령 본문이 없었으므로 이번 존재 3/3을 과거 결과에 소급하지 않는다. sensitive_claim은 게이트의 고정 종류 코드이며 실제 초안 문구나 의미적 오류 세부 내용을 저장·복원한 것이 아니다.

dev-021의 검색 누락은 실패 설명이 될 수 없고, dev-023의 검색 누락은 무효 인용·초안 불일치와 중첩된다. 합성 반례는 게이트가 각 고정 조건을 구분해 HOLD함을 보여 주지만 실제 모델이 왜 그 인용/초안을 택했는지는 확인하지 못한다. 두 사례에서 서로 다른 실패를 한 후보의 단일 원인으로 확정할 증거가 없어 P9는 보류한다. 합성 gold는 독립 인간 검토가 없다.

## 재현·검증

저장소 루트에서 실행한다. 기존 산출물 경로는 덮어쓰지 말고 새 경로를 지정한다.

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
  python scripts/run_eval.py --mode local_model --split dev --case-id dev-021 --case-id dev-023 --output "evidence/runs/p85-dev-repeat-$n"
  if ($LASTEXITCODE -ne 0) { throw "product run failed" }
}
python scripts/analyze_p85_gate_repeats.py evidence/runs/p85-dev-repeat-1 evidence/runs/p85-dev-repeat-2 evidence/runs/p85-dev-repeat-3 --output evidence/p85-gate-separation-audit.json
python -m pytest -q tests/test_p85_gate_diagnosis.py
```

전체 Python·OpenSpec strict는 [원격 Actions 50803163301](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50803163301) 성공이다. 실제 모델 평가와 CI는 별개다.

**A/B/C AI 판정:** A(모델/게이트)는 두 사례 모두 잘못된 추가 인용과 초안 제한 규칙이 별도로 차단함을 확인했다. B(자료/검색)는 dev-021의 완전 노출, dev-023의 부분 노출과 질문 gold/게이트 유효성 차이를 분리했다. C(안전/인수)는 6/6 HOLD·승인/POST/티켓 0과 원시/요약 관계를 확인했다. 이들은 AI 검토 관점이며 독립 인간 전문가·정답 심사가 아니다.
