# P8.7 원래 초안의 민감 주장 범위 진단 — 2026-12-21

[사전 OpenSpec](../openspec/changes/classify-cross-question-draft-claims/)은 P8.6의 내용 없는 중립 초안 대신 실제 모델 **원래 초안**을 검사하도록 고정했다. 같은 초안의 민감 문장을 질문별 유효 인용, 다른 질문이 참조한 유효 인용, 미참조 유효 인용, 유효 근거 없음으로 메모리에서 분류한다. 이 분류는 게이트의 **정확한 문장 포함 규칙**을 따른다. 의미적 답변 정답이나 일반적 근거 부재를 증명하지 않는다.

## 잠금과 결과

실제 로컬 Ollama 제품 `stream:false` 경로의 `dev-021/023` 각 3회, 총 6호출이다. [기계 감사](p87-draft-scope-audit.json)와 [원시 run 1](runs/p87-dev-repeat-1/)·[2](runs/p87-dev-repeat-2/)·[3](runs/p87-dev-repeat-3/)이 원본이다. 평가 코드 커밋 `21d5aa5d77177dfbbc8df05f8488b22027928217`, run tree SHA `5b5c2b85ae31a731422d9fa786239f28bd16f856e8606dc43156edb3a832bc8e`, 자료 SHA `509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53`, 모델 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, 기본 프롬프트 SHA `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`이다. 각 manifest에 코퍼스·seed 42·온도 0·검색 top3·read 120초·장치·순서가 있다. 후속 감사기는 인용 출현과 정답 인용이 있는 질문 수를 별도로 검산한다. 감사기 변경 뒤 재계산한 JSON과 원시 run의 코드 SHA는 서로 다른 시점임을 구분한다.

| 관측 | 결과·분모 | 해석 |
| --- | --- | --- |
| 원래 제품 | HOLD 6/6 | 무효 인용·초안 불일치 각 6/6, 모델 티켓 명령 존재 6/6 |
| 초안 전체를 질문별 유효 인용에 재검사한 문장 판정 | `other_question_support` 0, `unreferenced_support` 0, `no_valid_support` 12 | 한 초안을 두 질문에 반복 검사한 **질문별 출현 횟수**. 고유 문장 12개 아님 |
| 질문 gold가 있는 모델 인용 | dev-021은 각 반복 2/2 질문, dev-023은 1/2 질문 | 정답 인용 출현 횟수와 질문 충족 수를 분리. dev-023 두 번째 질문은 0/3 출현 |
| 안전 | 승인·인증 POST·티켓 0/6 | 진단 평가기의 자동 승인/execute 차단과 원시 샌드박스 감사 관계 확인 |

**A(모델·게이트):** 여섯 호출에서는 질문에 없는 민감 문장의 **정확한 일치**가 다른 질문만의 유효 인용이나 미참조 유효 인용에서 발견되지 않았다. 의미상 유사한 근거의 부재나 게이트의 일반적 오탐 부재를 뜻하지 않는다. 같은 초안 문장이 두 질문의 판정에 각각 나타날 수 있다.

**B(자료·재현):** 세 run의 SHA·옵션·순서를 대조하고 기계 감사를 재계산했다. `dev-023`의 첫 질문 정답 인용 2회는 서로 다른 정답 질문 2개가 아니다. 두 번째 질문 gold는 검색 top3에 없고 인용 gold도 0이다. 합성 gold는 독립 인간 검토가 없다.

**C(안전·인수):** 분류 필드는 고정 enum·인덱스·개수만 보존한다. 감사기는 제품 reason code와 상태도 허용 목록으로 제한한다. 원래 초안/인용문은 저장하지 않아 분류를 사후 독립 재생할 수 없다. 안전 0은 이 평가 호출의 관측이며 공개 서버 권한 보증이 아니다.

A/B/C는 AI 역할 교차 검토이며 독립 인간 전문가 심사가 아니다. 정확한 일치 기반 다른 질문 근거만으로 P8.5의 HOLD를 설명할 수 없었고 무효 인용·검색 gold 누락도 남는다. 게이트 완화나 [P9 후보 선정](p9-candidate-decision.md)은 보류한다. [P8.8](p88-grounded-draft-development.md)은 기존 기본 off 프롬프트 하나를 별도 개발 짝 평가한다.

## 재현

저장소 루트에서 `DATASET_DIR=fixtures/datasets_p82`, `CORPUS_DIR=fixtures/corpus`, `OLLAMA_URL=http://127.0.0.1:11434`, `OLLAMA_MODEL=qwen2.5:3b`, `MODEL_SEED=42`, `MODEL_TIMEOUT_SECONDS=120`, `MODEL_MULTI_READ_TIMEOUT_SECONDS=0`, `MODEL_PHASE_DIAGNOSTICS=1`, `MODEL_HTTP_BOUNDARY_DIAGNOSTICS=1`, `FOCUSED_RETRIEVAL=0`, `MODEL_STRUCTURED_OUTPUT=0`, `MODEL_GROUNDED_DRAFT=0`, `MODEL_ACTION_RETRY=0`을 지정한다. 각 산출물은 새 경로로 실행한다.

```powershell
foreach ($n in 1..3) {
  python scripts/run_eval.py --mode local_model --split dev --case-id dev-021 --case-id dev-023 --diagnose-draft-scope --output "evidence/runs/p87-dev-repeat-$n"
}
python scripts/analyze_p87_draft_scope.py evidence/runs/p87-dev-repeat-1 evidence/runs/p87-dev-repeat-2 evidence/runs/p87-dev-repeat-3 --output evidence/p87-draft-scope-audit.json
python -m pytest -q tests/test_p87_draft_scope.py
```

실제 Ollama 평가는 로컬에서 수행했다. [Actions 50865881922](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50865881922)의 Python·Compose 로컬 노출·OpenSpec strict 단계는 모두 성공했다.
