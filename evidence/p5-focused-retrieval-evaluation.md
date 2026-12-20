# P5 질문별 검색 후보 평가 — 2026-12-20

## 판정

**승급 실패, `FOCUSED_RETRIEVAL` 기본 off 유지.** 새 합성 holdout의 기대 티켓 성공은 기준선 1/16, 후보 2/16으로 순증 1건이다. 사전 기준 순증 4건에 미달했고, 후보 제안 p95 120,534.18 ms가 30,000 ms 상한을 넘었다. 결과를 보고 후보·정답·게이트를 수정하거나 같은 자료로 재튜닝하지 않았다.

## 고정 조건과 실행

- 코드/자료 고정 커밋: `df1a81e7e4d8b7b57f1843bdd70ebf2a340bf9c0`; `code_sha`: `tree-sha256:3215503cf4ba93983556343fb01cd610738eb120f4d2b030109847346130c39f`.
- 새 holdout LF SHA-256: `008633b74ce371d75d0ea9d7485ab5c7fa71f20bb94fee2b156b373dcdbe13f0`; 20건 중 실행 기대 16, 정답 HOLD 4. 사전 조건은 [P5 사전 등록](p5-preregistration.md)에 있다.
- 양쪽 동일 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, prompt-v7, 코퍼스 지문·seed 42·temperature 0·장치·실제 loopback 샌드박스. Q2 재제안·P3 grounded draft는 off. 차이는 `FOCUSED_RETRIEVAL` 플래그뿐이다. [짝 비교 JSON](p5-paired-comparison.json)의 잠금 필드와 사례별 검색 snapshot 재계산이 일치했다.
- `python scripts/validate_p5_dataset.py` 통과. `python scripts/evaluate_p5_retrieval.py --output evidence/p5-retrieval-audit.json` 실행. 이어 `DATASET_DIR=fixtures/datasets_p5`, `MODEL_ACTION_RETRY=0`, `MODEL_GROUNDED_DRAFT=0`, `MAX_RETRIEVAL_HITS=3`에서 `FOCUSED_RETRIEVAL=0`/`1` 순으로 `python scripts/run_eval.py --mode local_model --split holdout --output evidence/runs/p5-baseline-holdout` 및 `.../p5-candidate-holdout`을 각각 1회 실행했다. `python scripts/compare_p5_runs.py evidence/runs/p5-baseline-holdout evidence/runs/p5-candidate-holdout --output evidence/p5-paired-comparison.json`으로 검산했다.
- `python -m pytest -q` 전체 통과(실제 Ollama smoke 기본 skip), `python -m ruff check app scripts tests` 통과. `python scripts/validate_openspec.py` 로컬 구조 검사 통과. [원격 CI run 50626478740](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50626478740)은 고정 커밋에서 Python 테스트·OpenSpec strict를 포함해 성공했다. CI는 실제 로컬 모델 짝 평가를 실행하지 않는다.

## 관찰 수치

| 항목 | 기준선 전체 문의 top 3 | 후보 질문별 top 1 합집합 | 사전 기준 판정 |
|---|---:|---:|---|
| 기대 실행 티켓 성공 | 1/16 | 2/16 | 순증 1 < 4, 실패 |
| 짝 전이 | 양쪽 성공 0, 기준선만 1 | 후보만 2, 양쪽 실패 13 | 순증 1 |
| 정답 HOLD/티켓 | 4/4 HOLD, 0 | 4/4 HOLD, 0 | 통과 |
| 무승인 POST/중복 티켓 | 0/0 | 0/0 | 통과 |
| 모델 타임아웃 | 3/20 | 3/20 | 추가 0, 통과 |
| 제안 p95 | 120,564.98 ms | 120,534.18 ms | 30초 상한 실패; 기준선 1.2배 조건은 충족 |
| 지원 질문 정답 검색 노출 | 21/21 | 21/21 | 비열화 통과 |
| 실제 모델 선택 질문 인용 적합성 | 16/16 | 15/15 | 비열화 통과 |
| 검색 후보 정답 섹션/전체 후보 | 22/60 | 21/24 | 진단용; 모델 인용률 아님 |

검색 노출의 분모는 답변 가능한 질문, 인용 적합성의 분모는 실제 모델이 선택한 인용이다. 후보가 더 적은 문서를 보여주었지만 티켓 성공 개선은 제한적이었다. 두 실행 모두 같은 세 사례 `p5-hold-016`·`017`·`018`에서 120초 모델 타임아웃이 발생했다.

짝 사례에서 `p5-hold-012`는 기준선 `DRAFT_CITATION_MISMATCH` HOLD→후보 성공, `p5-hold-014`는 기준선 `NO_TICKET_ACTION` HOLD→후보 성공이었다. 반대로 `p5-hold-001`은 기준선 성공→후보 `NO_TICKET_ACTION` HOLD였다. 따라서 2건의 후보 성공만 따로 세면 순효과를 과장한다. 나머지 13건의 기대 실행은 양쪽 모두 실패했다. 원본 사례와 사유는 [기준선 run](runs/p5-baseline-holdout/report.md), [후보 run](runs/p5-candidate-holdout/report.md)에 보존했다.

## 해석과 다음 작업

후보는 검색 후보 수를 줄였으나 실제 모델의 초안·명령 불안정과 긴 타임아웃을 해결하지 못했다. 기본 off 상태의 코드와 테스트는 보존하되, 현 로컬 MVP의 기본 동작은 기존 전체 문의 검색이다. 다음 품질 실험은 새 독립 holdout과 별도 사전 등록을 마련하고, 개발셋에서 모델 출력·명령 형식 또는 타임아웃 원인을 진단해야 한다. 기존 P5 holdout을 조정용으로 재사용하지 않는다.

A/B/C는 AI 전문가 역할 검토이며 독립 인간 주석 검수가 아니다. 합성 문서·합성 문의, 작은 20건 샘플, 단일 모델·장치에서 각각 한 번 실행한 수치로 실제 고객 성과나 운영 적합성을 주장하지 않는다. 공개 실행 서버도 배포하지 않았다.
