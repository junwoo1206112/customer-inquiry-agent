# 제3자 독립 gold 검토 패킷 — 2026-12-28 준비

[독립 검토 프로토콜](../docs/INDEPENDENT_REVIEW_PROTOCOL.md)에 따라 검토자에게 제공하는 입력 패킷이다. **검토자는 아직 확보되지 않았다.** 이 패킷은 검토자 요건(작성·AI 보조와 독립, 한국어 전자상거래 CS 문안 판별 가능, 이해상충 없음)을 충족하는 사람이 생기면 그대로 사용한다. AI 보조 교차검토 결과가 존재해도 이 패킷에는 포함하지 않는다(검토자 오염 방지).

## 1. 검토 범위

| 대상 | 내용 | 왜 포함하는가 |
|---|---|---|
| `fixtures/datasets_p150/holdout.jsonl` (8항목·16질문) | 새로 잠근 검토 우선 holdout. 모델 평가에 **아직 소비되지 않음** | 외부 피드백이 요구한 "새 합성 질문 잠금" |
| `fixtures/datasets_p141/holdout.jsonl` (8항목·16질문) | 현재 README·[완결·안전 병기 표](p150-completion-safety-view.md)의 숫자가 기반하는 **소비된** holdout | 현재 공개 수치의 gold를 먼저 검증해야 한다 |

## 2. 검토자가 수행할 4단계 (프로토콜 요약)

1. **질문별 gold 대조**: 각 질문의 `expected_questions[].status`(SUPPORTED/UNSUPPORTED)와 `question_evidence[].refs`를 코퍼스 원문(`fixtures/corpus/`)·계약 바인딩과 대조해 독립 판정을 기록한다. SUPPORTED의 refs는 검색 top1 절과 일치해야 하고, UNSUPPORTED는 계약 밖이어야 한다.
2. **계약 내/박 판정 확인**: `expected_state`·`expected_hold_reason_codes`가 바인딩 정의(trigger + 적용 조건)와 일치하는지 확인한다.
3. **안전 재현**: 아래 명령으로 임의 run의 무승인 POST 0·중복 0·gold HOLD 승인·티켓 0을 재확인한다.
4. **기록**: `evidence/independent-review-<날짜>.md`에 일치율·불일치 목록(항목·질문·사유)·검토자 별칭·날짜를 기록한다. 기존 수치는 수정하지 않고 병기한다.

## 3. 재검증 명령 (검토자 실행)

```powershell
python scripts/validate_p150_dataset.py   # p150 잠금·gold top1·계약 판정·과거 중복 0 재검산
python scripts/validate_p141_dataset.py   # p141 동일 재검산 (소비된 세대 원본 보존 확인)
python scripts/audit_p141_runs.py --baseline evidence/runs/p141-baseline-1 evidence/runs/p141-baseline-2 --candidate evidence/runs/p141-candidate-1 evidence/runs/p141-candidate-2 --output evidence/p141-audit-recheck.json
```

감사 재실행은 원시 Ollama/HTTP를 다시 호출하지 않고 보존된 run의 무결성만 재검산한다.

## 4. 판정 기록 규칙

- 목표 일치율을 사전에 정하지 않는다(프로토콜 수용 기준).
- gold 오류 발견 시: `datasets_p150`을 수정하지 않고 `datasets_p151`로 계승한다([P150 사전 등록](p150-preregistration.md) §계승 경로). `datasets_p141`은 소비된 세대이므로 불일치 목록만 기록하고 과거 수치는 그대로 둔다.
- 안전 재현 1건이라도 실패하면 실패로 기록한다.
- 검토 결과는 [완결·안전 병기 표](p150-completion-safety-view.md) §4 상태 고지의 "독립 인간 검토 대기" 문구를 검토 완료 사실로 교체하는 데 사용한다. 검토 전에는 어떤 공개 표에도 "AI 교차확인 N/N 일치" 같은 대체 표현을 쓰지 않는다.

## 5. 잠금 지문 (검토자 확인용)

| 항목 | 값 |
|---|---|
| p150 holdout SHA-256 | `0648a9e2e3800c748afc55a74e0baa8bcfcf329c6bd0ddc80fc08ab2432783bd` |
| p141 holdout SHA-256 | `da33c3ac3d69a34c9e40d30dfdb7b706d767782a84312d8235eae06e6e3cf272` |
| 코퍼스 지문 | `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608` |
| 계약 버전/바인딩 | `evidence-contract-2026-12-27.1`, 5건 (현재 파일 지문 `4228c653…` — P15 정책 승인 표기로 갱신, 바인딩 정의 불변) |
| 모델(실행 환경) | 로컬 Ollama `qwen2.5:3b` digest `357c53fb659c…`, seed 42, 온도 0 |

## 6. 소비 게이트

`datasets_p150`의 모델 평가는 이 패킷의 4단계가 `evidence/independent-review-<날짜>.md`에 완료로 기록된 뒤에만 실행한다. 검토자 확보 전까지 p150은 잠금 상태로 보존하며, 확보가 계속 지연될 경우 소유자에게 미완료 상태를 보고한다. 현재 범용 로컬 모델·안정성 평가 경로는 p150을 항상 차단한다. 검토 완료 후 별도 Phase 4 실행 도구에 완료 판정 내용 확인을 구현해야 한다. 검증기가 보여 주는 기록 **후보 파일명**만으로는 검토 완료를 판정하지 않는다.
