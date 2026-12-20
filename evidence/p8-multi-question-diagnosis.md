# P8 복수 질문 실패 원인 진단 — 2026-12-20

## 범위·출처

[P8 OpenSpec](../openspec/changes/diagnose-multi-question-failures/)에 따라 로컬 `qwen2.5:3b`의 **개발용 합성 사례** 3건을 실제 FastAPI 제안·서버 게이트·loopback 샌드박스 HTTP 경로로 2회 반복하고, 별도 스트리밍 요청을 사례별 2회 관찰했다. 실고객 자료·외부 실무 시스템은 사용하지 않았다. `dev-017`은 원래 개발셋 사례를 재사용했고 `dev-021`·`dev-022`는 새 AI 보조 작성 사례다. [P8 자료 manifest](../fixtures/datasets_p8/manifest.json)의 개발 SHA-256은 `fe1db4f00a84003fbe61da2a355d8b74280f227a62bffa01856d11f770a3baa0`, holdout은 **0건**이다. 독립 인간 정답 검토는 없으며 P9 승급 자료가 아니다.

제품 [1회차](runs/p8-dev-repeat-1/manifest.json)·[2회차](runs/p8-dev-repeat-2/manifest.json)와 [스트리밍 반복](p8-stream-repeats.json)은 모두 고정 커밋 `9554a54c058b1ca30639a0d8e3a586036d299677`, 코드 SHA `tree-sha256:e65f771993440b847c43b319b8abbf05621feca5040a7d03afe03a2c32c4aaf4`, 모델 digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, `prompt-v7`/프롬프트 SHA `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, 코퍼스 지문 `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`, seed 42·temperature 0·top 3 전체 문의 검색이다. 기준선 설정에서 P5/P6/P7 후보는 모두 off이고 제품의 모델 read 제한은 120초다. 각 manifest에 장치·호스트·자료 버전·시각을 보존했다.

## 교차 검산 결과

[자동 진단 합본](p8-diagnosis.json)은 원시 JSONL↔요약·안전 감사, 두 run의 고정 환경, 자료 SHA, 스트리밍 출처를 대조한다. 기대 근거는 세 사례의 5개 고유 주석 중 **각 제품 run에서 5/5** 모두 검색 top 3에 노출됐다. 아래 ‘HOLD 사유’는 중첩 가능하며 각 사례 2회 반복의 관찰이다.

| 사례·정답 | 제품 경로 2회 | 별도 스트리밍 2회 | 해석 |
|---|---|---|---|
| `dev-017`, 지원+미지원 질문, 정답 HOLD | `MODEL_TIMEOUT` 2/2, 120.17초 내외, 질문 상태 0/2, 티켓 0 | 첫 이벤트 0/2, 첫 텍스트 0/2, 완료 0/2; 각 25초 부모 제한 종료 | 정답 HOLD라도 미지원 질문 판별에 도달하지 못함. 내부 정체 위치 미확정 |
| `dev-021`, 지원 질문 2개, 티켓 기대 | 응답 2/2 약 3.14초, 질문 상태 2/2, `CITATION_NOT_APPLICABLE`+`DRAFT_CITATION_MISMATCH` 각 2/2, 티켓 0 | 첫 이벤트·첫 텍스트·완료 각 2/2; 첫 텍스트 390–422ms | 정답 근거 2개가 검색됐지만 불필요한 계정 문서도 3위에 있었고 모델이 이를 두 질문에 무효 인용함. 초안 불일치도 중첩되어 단일 원인을 확정할 수 없음 |
| `dev-022`, 지원 질문 2개, 티켓 기대 | `MODEL_TIMEOUT` 2/2, 120.17초 내외, 질문 상태 0/2, 티켓 0 | 첫 이벤트 0/2, 첫 텍스트 0/2, 완료 0/2; 각 25초 부모 제한 종료 | 정답 근거 2개 노출 후 응답을 받지 못함. 검색 누락 증거는 없음 |

제품 경로 **6호출 중 모델 타임아웃 4**, 게이트 HOLD 2, 기대 티켓 4호출 중 성공 0, 승인 검증 POST 0, 생성 티켓 0, 무승인 POST 0, 정답 HOLD 티켓 0이다. 스트리밍 **6호출 중 완료 2·첫 이벤트/첫 텍스트 2·25초 부모 제한 종료 4**였다. `HTTPX`의 제품 read timeout은 전체 생성 기한이 아니라 다음 데이터까지의 비활동 제한이며, 스트리밍 `stream:true`와 제품 `stream:false`는 다른 요청이다. 따라서 ‘생성이 무출력으로 정체됐다’는 내부 원인은 이 결과만으로 증명되지 않는다. 더 빠른 HOLD는 성공이 아니다.

## A/B/C 교차 판단과 조치

| AI 검토 관점 | 독립 발견 | 교차 결론 |
|---|---|---|
| A — 모델·게이트 | 두 사례가 반복 타임아웃이고 한 사례는 모델 응답 후 무효 인용·초안 불일치 | 지연 문제와 게이트 문제를 한 후보로 묶지 않는다. 모델 내부 원인과 우선 품질 레버는 아직 미확정 |
| B — 자료·검색 | 원본 개발셋 복수 질문은 `dev-017` 1건뿐. P5/P7 공개 holdout은 개발 대조로만 적합. 새 개발 2건의 정답 근거는 top 3에 노출 | 개발셋 3건·반복 2회 분모를 명시하고 P7 공개 holdout으로 P9 후보를 선택하지 않는다. 검색 노출을 모델 성공으로 세지 않는다 |
| C — 재현·안전 | 첫 스트리밍 JSON 이벤트와 첫 실제 텍스트는 다를 수 있고, 제품 `MODEL_TIMEOUT`에는 네트워크 단계가 포함될 수 있다 | 첫 이벤트/첫 텍스트를 별도 계측하고 원문·프롬프트·비밀을 저장하지 않는다. 제품 승인·POST·티켓 감사와 별도 스트리밍 한계를 분리한다 |

이 A/B/C는 독립 인간 전문가나 외부 검증이 아닌 AI 역할 교차 검토다. P9의 **단일 후보 선택은 보류**한다. 다음 품질 작업이 필요하면 제품 비스트리밍 호출의 digest/연결/응답 대기 단계와 완료 통계를 추가로 분리하고, 개발 질문·반복 수를 늘려 타임아웃 및 게이트 실패를 재현한 뒤 후보 한 가지를 사전 등록한다. P9 새 잠긴 합성 holdout과 안전·성공·지연 게이트는 후보 실험 전에 별도 OpenSpec으로 고정해야 한다.

## 구현 중 발견·재현

첫 두 제품 run의 `--case-id` 인자가 계약 평가 분기로 잘못 연결된 결함을 결과 검산에서 발견했다. 두 run은 `fixtures/datasets_p8/dev.jsonl`의 **전체 3건**을 실행했으므로 위 분모·자료 SHA는 유효하며 manifest `selected_case_ids=null`도 그대로 둔다. 이후 인자 연결을 고쳐 [1건 선택 검증](runs/p8-selection-check/manifest.json)에서 `selected_case_ids=["dev-021"]`, 원시 1행·요약 1건을 확인했다. 결함 수정 후 선택 검증의 코드 SHA는 첫 두 반복과 다르므로 세 번째 반복으로 합산하지 않는다.

```powershell
$env:DATASET_DIR='fixtures/datasets_p8'
$env:MODEL_ACTION_RETRY='0'; $env:MODEL_GROUNDED_DRAFT='0'; $env:FOCUSED_RETRIEVAL='0'; $env:MODEL_STRUCTURED_OUTPUT='0'; $env:MAX_RETRIEVAL_HITS='3'
Remove-Item Env:MODEL_MULTI_READ_TIMEOUT_SECONDS -ErrorAction SilentlyContinue
python scripts/run_eval.py --mode local_model --split dev --output evidence/runs/p8-recheck-UNIQUE-1
python scripts/run_eval.py --mode local_model --split dev --output evidence/runs/p8-recheck-UNIQUE-2
python scripts/diagnose_p8_streams.py --case-id dev-017 --case-id dev-021 --case-id dev-022 --repeats 2 --output evidence/p8-stream-UNIQUE.json
python scripts/analyze_p8_diagnosis.py evidence/runs/p8-recheck-UNIQUE-1 evidence/runs/p8-recheck-UNIQUE-2 --stream evidence/p8-stream-UNIQUE.json --output evidence/p8-analysis-UNIQUE.json
```

`UNIQUE`는 기존 파일과 겹치지 않는 실행 태그로 바꾸고 각 명령이 성공했을 때만 다음 단계로 진행한다. 이 재실행은 실제 Ollama 모델·loopback 샌드박스가 필요하다. 기존 증거 검산은 `python scripts/analyze_p8_diagnosis.py evidence/runs/p8-dev-repeat-1 evidence/runs/p8-dev-repeat-2 --stream evidence/p8-stream-repeats.json --output evidence/p8-diagnosis-recheck.json`이다. 원격 CI는 실제 모델을 재평가하지 않는다.

증거·도구 반영 커밋 `96da89452d0e0e4dcf6a51e7ce49189aadd5234a`의 [Actions run 50693277275](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50693277275)는 `completed/success`였고 Python 전체 테스트·Compose 로컬 노출 검사·OpenSpec CLI 2.4.1 strict 단계가 모두 성공했다. 로컬 Ruff, OpenSpec 구조 검사, 상대 링크 누락 0건, `git diff --check`도 통과했다. CI의 성공은 실제 Ollama 반복 결과를 대체하지 않으며 위 원시 run을 별도 보존한다.
