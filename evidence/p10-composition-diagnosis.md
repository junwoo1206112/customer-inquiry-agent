# P10 질문별 결합 진단 — 합성 개발 자료

## 사전 계약과 재현

2026-12-22에 새 합성 개발 5건, LF SHA `4af30c4f18cbec468e55263510162f3836b1a7f4d91540cd8d6c135eeaa314fd`, 단계 enum과 중단 조건을 [OpenSpec](../openspec/changes/trace-question-composition/) 및 커밋 `86886c0`에 실제 모델 실행 전에 고정했다. P9 holdout은 실행하거나 튜닝에 사용하지 않았다. 이전 사례와 ID/template 동일 0, 최대 문자 3-gram 유사도 0.240이지만 같은 합성 코퍼스의 주제를 공유한다. 독립 인간 gold 검토는 없다.

동일 코드 SHA `86886c078ebcafb5de71eca3d269e48e64b58538`, `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, seed 42, 온도 0, 30초, 집중 검색·질문별 모델·정확 인용 초안·단계 진단 on으로 `local_model --split dev`를 세 번 실행했다. 코퍼스 fingerprint·프롬프트 SHA·장치/호스트 및 나머지 조건의 정확한 값은 [감사 JSON](p10-audit.json)의 `provenance`에 있다. 원본은 `evidence/runs/p10-diagnostic-{1,2,3}/` 각각의 manifest·summary·cases JSONL이다.

```powershell
$env:DATASET_DIR='fixtures/datasets_p10'; $env:MODEL_TIMEOUT_SECONDS='30'; $env:MODEL_SEED='42'; $env:FOCUSED_RETRIEVAL='1'; $env:MODEL_PER_QUESTION='1'; $env:MODEL_QUOTE_DRAFT='1'; $env:MODEL_PHASE_DIAGNOSTICS='1'; $env:MODEL_GROUNDED_DRAFT='0'; $env:MODEL_STRUCTURED_OUTPUT='0'; $env:MODEL_ACTION_RETRY='0'
foreach ($i in 1..3) { python scripts/run_eval.py --mode local_model --split dev --output "evidence/runs/p10-diagnostic-$i" }
python -m scripts.audit_p10_runs evidence/runs/p10-diagnostic-1 evidence/runs/p10-diagnostic-2 evidence/runs/p10-diagnostic-3 --output evidence/p10-audit.json
```

## 관측과 판정

| 사례 | 정답 | 세 반복의 제품 결과 | 고정 진단 단계 |
| --- | --- | --- | --- |
| p10-dev-001 상품/쿠폰·재입고 | PROPOSED, 지원 2 | `MODEL_INVALID_JSON` HOLD 3/3 | `action_contract`, 질문 0 |
| p10-dev-002 계정/로그인·탈퇴 | PROPOSED, 지원 2 | `MODEL_INVALID_JSON` HOLD 3/3 | `action_contract`, 질문 1 |
| p10-dev-003 결제/현금영수증 | PROPOSED, 지원 2 | `MODEL_INVALID_JSON` HOLD 3/3 | `action_contract`, 질문 0 |
| p10-dev-004 재입고·매장 재고 | HOLD, 미지원 1 | `QUESTION_UNSUPPORTED` HOLD 3/3 | `complete` |
| p10-dev-005 발송 후 변경·주차비 | HOLD, 미지원 1 | `MODEL_INVALID_JSON` HOLD 3/3 | `category_mismatch`, 질문 1 |

15개 실제 제품 호출의 분포는 `action_contract` 9, `category_mismatch` 3, `complete` 3이다. timeout 0, 검증 티켓 0, 승인 0, 인증 POST 0, 무승인 POST 0, 중복 티켓 0이었다. 정답 HOLD 6회 중 **사유까지 정확한 경우는 3회**다. 지원 문의 9회는 모두 제안 실패다. `action_contract`는 지원 하위 제안의 ticket action 누락 **또는** category 불일치를 하나로 묶은 단계이므로 그 내부 세부 원인은 아직 판별하지 못한다. 결합 이전의 모델 내용이나 민감한 원문을 진단 필드에 남기지 않았다. HOLD 사유가 오류 차단인 3회를 의미적 미지원 성공으로 세지 않았다.

사전 OpenSpec은 실패가 여러 독립 단계로 분포하면 P11 **단일 수정 선택을 보류**하도록 정했다. 두 단계가 3회씩 반복되었으므로 P11의 시작 조건은 충족되지 않았다. 제품 기본값 `FOCUSED_RETRIEVAL`, `MODEL_PER_QUESTION`, `MODEL_QUOTE_DRAFT`는 off를 유지한다. 다음에는 새 개발 사례와 허용 목록 진단으로 `action_contract`의 누락/불일치와 category 원인을 각각 좁히고, 한 수정의 실패 전후 반례·안전 계약을 결과 전에 고정해야 한다. 그 뒤 P11 개발 반복을 진행할 수 있다. 이 개발 결과는 P12 승급이나 실제 고객 성과의 근거가 아니다.

## 검증 범위

`python -m pytest -q` 전체 통과, P10 결정론적·HTTP 관련 테스트 6개 통과, 변경 파일 Ruff 통과. [원격 Actions run 51025358860](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51025358860)에서 P10 사전 등록 커밋의 테스트와 OpenSpec strict 검증이 성공했다. 감사 스크립트는 원시 3개 run의 summary 일치, 코드/자료/모델/프롬프트/코퍼스/호스트 조건, 진단 필드 허용 목록, 안전 이벤트 관계와 정답 HOLD 실제 상태·중복 티켓을 대조해 [감사 JSON](p10-audit.json)을 출력한다. 정답 HOLD를 제안 상태로 바꾸거나 중복 티켓 수를 변조한 반례 2개는 감사에서 거부된다. 실행 결과는 작은 자체 합성 5건×3회이며 15건의 독립 고객 사례가 아니다. P11 수정과 새 holdout 검증은 아직 없다.
