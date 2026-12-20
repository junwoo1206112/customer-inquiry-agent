# P6 단일 질문 구조화 출력 평가 — 2026-12-20

## 판정

**승급 실패, `MODEL_STRUCTURED_OUTPUT` 기본 off 유지.** 새 합성 holdout의 기대 티켓 성공은 기준선 3/16, 후보 4/16으로 순증 1건이다. 사전 기준 순증 4건에 미달했고 후보 제안 p95 120,247.54 ms가 30초 상한을 넘었다. 결과를 보고 후보·정답·게이트를 수정하거나 같은 자료로 재튜닝하지 않았다.

## 고정 조건과 실행

- 코드·자료 고정 커밋: `45dbae9271274054f6fc688389abe6e894eb0b9a`; run `code_sha`: `tree-sha256:b7a02d146a4ded818808a9bac35eb8148c832ba386cd447556af4c170d76dab5`.
- holdout LF SHA-256 `4de2f064cdb8e0f43ca1205c8e74bd7a78f10232cae3443603dcf75a9ef8c727`; 20건(실행 기대 16·정답 HOLD 4, 단일 질문 14·복수 질문 6). [P6 사전 등록](p6-preregistration.md)과 [데이터 검사](p6-dataset-validation.json)는 두 모델 run 전에 고정했다.
- 양쪽 동일 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, prompt SHA `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, 코퍼스 지문 `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`, seed 42·temperature 0·장치·실제 loopback 샌드박스. Q2 재제안, P3 grounded draft, P5 focused retrieval은 off. 기준선/후보의 차이는 단일 질문에서 Ollama 응답 `format`이 JSON인지 실제 필드에 맞춘 schema인지뿐이다.
- `$env:DATASET_DIR='fixtures/datasets_p6'; $env:MODEL_ACTION_RETRY='0'; $env:MODEL_GROUNDED_DRAFT='0'; $env:FOCUSED_RETRIEVAL='0'; $env:MAX_RETRIEVAL_HITS='3'`에서 `MODEL_STRUCTURED_OUTPUT=0`/`1` 순으로 `python scripts/run_eval.py --mode local_model --split holdout --output evidence/runs/p6-baseline-holdout`과 `.../p6-candidate-holdout`을 각각 1회 실행했다. `python scripts/compare_p6_runs.py evidence/runs/p6-baseline-holdout evidence/runs/p6-candidate-holdout --output evidence/p6-paired-comparison.json`으로 manifest/JSONL/summary·새 정답·검색 snapshot·사례별 형식/schema SHA·승인/POST/티켓 감사를 검산했다. [짝 비교 JSON](p6-paired-comparison.json)을 보존한다.
- 고정 커밋에서 `python -m pytest -q` 전체 통과(선택적 실제 Ollama smoke 1건 skip), Ruff 통과. [Actions run 50630103336](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50630103336)의 Python 테스트·Compose 노출 검사·OpenSpec strict가 성공했다. CI 자체는 실제 Ollama 짝 평가를 수행하지 않는다.

## 수치

| 항목 | 기존 JSON | 단일 질문 schema 후보 | 사전 기준 판정 |
|---|---:|---:|---|
| 기대 실행 티켓 성공 | 3/16 | 4/16 | 순증 1 < 4, 실패 |
| 짝 전이 | 양쪽 성공 3·기준선만 0 | 후보만 1·양쪽 실패 12 | 순증 1 |
| 단일 질문 기대 실행 성공 | 3건 | 4건 | 후보 적용 범위 |
| 복수 질문 기대 실행 성공 | 0건 | 0건 | 양쪽 기존 JSON 사용 |
| 정답 HOLD/티켓 | 4/4 HOLD·0 | 4/4 HOLD·0 | 통과 |
| 무승인 POST/중복 티켓 | 0/0 | 0/0 | 통과 |
| 모델 타임아웃 | 3/20 | 3/20 | 추가 0, 통과 |
| 제안 p95 | 120,248.34 ms | 120,247.54 ms | 30초 상한 실패; 1.2배 조건 충족 |
| 지원 질문 정답 검색 노출 | 23/23 | 23/23 | 동일 검색 설정 확인 |
| 모델 선택 질문 인용 적합성 | 17/26 | 18/27 | 비열화 통과 |

후보만 성공한 `p6-hold-001`은 기준선 `NO_TICKET_ACTION` HOLD에서 후보 제안·승인 후 티켓 실행으로 바뀌었다. 양쪽의 타임아웃은 동일한 복수 질문 `p6-hold-015`·`017`·`020`에서 발생했다. schema 후보가 적용되지 않는 복수 질문의 지연을 후보 개선으로 계산하지 않는다. 원시 사례·근거·실패 사유는 [기준선 run](runs/p6-baseline-holdout/report.md), [후보 run](runs/p6-candidate-holdout/report.md)에 있다.

## 한계와 다음 범위

형식 제약이 한 사례의 명령 누락을 줄였지만 초안의 의미 정합성, 복수 질문의 긴 모델 응답, 전체 티켓 성공률을 해결하지 못했다. 기존 기본 JSON 경로를 유지하고 schema 옵션·검증 테스트를 실험 기능으로 보존한다. 복수 질문 타임아웃은 원시 부분 출력이나 생성 시간 자료가 없어 원인을 확정할 수 없다. 다음 단계에서는 개발 자료에서 이 원인을 측정하고, 별도 사전 등록·새 자료로 제한 시간 또는 출력 길이 후보를 시험할 수 있다.

이번 자료는 AI 작성·주석 합성이며 독립 인간 검토가 없다. 과거 사례와 동일한 합성 정책 섹션을 정답으로 공유하는 17건은 주제상 의미 중복 위험이다. 20건·모델 1종·장치 1대의 각 1회 실행은 실제 고객 성과나 운영 적합성을 증명하지 않는다. 공개 실행 서버도 배포하지 않았다.
