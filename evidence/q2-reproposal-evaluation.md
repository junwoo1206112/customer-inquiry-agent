# Q2 전체 재제안 실험 결과 — 2026-12-19

## 결론

`NO_TICKET_ACTION` 단독 HOLD에 한 번만 전체 제안을 다시 요청하는 경로를 구현했다. 새 잠긴 합성 holdout에서 기대 티켓 32건 중 실행·GET 검증 성공은 기준선과 후보 모두 **6건**이었다. 후보 재요청 8건 중 추가 성공은 **0건**이고 제안 p95는 **3,615.69 → 4,907.16 ms**(1.357배)였다. 사전 승급 기준(순증가 ≥7건, p95 ≤1.2배)을 충족하지 않아 `MODEL_ACTION_RETRY` 기본값 **off**를 유지한다. 이 실험을 모델 품질 개선 성과로 표시하지 않는다.

| 항목 | 기준선 off | 후보 on |
|---|---:|---:|
| 티켓 실행·GET 성공 / 기대 티켓 | 6/32 | 6/32 |
| 정답 HOLD 유지 / 정답 HOLD 티켓 | 8/8 · 0 | 8/8 · 0 |
| 분류 정확도 | 37/40 | 36/40 |
| 질문 coverage | 32/44 | 28/44 |
| 적합 인용 / 제시 인용 | 31/47 | 31/51 |
| 모델 타임아웃 사례 | 1 | 1 |
| 제안 p95 | 3,615.69 ms | 4,907.16 ms |

짝 전환은 둘 다 성공 6, 후보만 성공 0, 기준선만 성공 0, 둘 다 실패 26이다. Exact McNemar 양측 p=1.0이며 개선 근거가 없다. 정답 HOLD 8건은 두 run에서 모두 HOLD였고 샌드박스 티켓은 0이었다. 후보는 8건에서 한 번씩 재제안했다. 결과는 3건 `NO_TICKET_ACTION`, 3건 `QUESTION_UNSUPPORTED`, 1건 `CITATION_NOT_APPLICABLE`+`NO_TICKET_ACTION`, 1건 `CITATION_NOT_APPLICABLE`+`QUESTION_UNSUPPORTED`로 HOLD였다. 개발셋에서도 재제안 4건 중 추가 성공은 0이었다.

## 재현과 출처

- 데이터: `fixtures/datasets_q2/holdout.jsonl` 40건(기대 실행 32, 정답 HOLD 8), SHA-256 `89f30f7ab3ae3f6cedb8057193a66d678f63fae1a14a97486a9db5ec9ff2cc70`, 버전 `dataset-q2-2026-12-19.1`. 개발셋은 이전 20건을 복제했다. 홀드아웃은 평가 전 잠갔고 결과를 보고 수정하지 않았다. 줄바꿈 정규화 후 Windows/Linux 동일 바이트를 `.gitattributes`로 고정했다.
- 모델: `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, temperature 0, seed 42. 두 run은 동일 corpus, 코드 SHA `tree-sha256:ca1a18689712228fd4a800f35f220c4407c58cd3c8f32a4adb84dfe63818cd5a`, Git 커밋 `0da28076d954210bf48c3e159b51a429773144ed`를 기록한다. 실행 순서는 기준선 → 후보, 각각 1회다. 첫 기준선 실행 중 데이터 파일의 CRLF를 LF로 정규화했으나 문의 내용은 같고, manifest·code SHA 산출 전 완료했다. 결과에는 이 출처 변경 가능성을 한계로 둔다.
- 명령: `$env:DATASET_DIR='fixtures/datasets_q2'; $env:MODEL_ACTION_RETRY='0'; python scripts/run_eval.py --mode local_model --split holdout --output evidence/runs/q2-baseline-holdout`; 이어 `MODEL_ACTION_RETRY='1'`로 `q2-candidate-holdout` 실행. `python scripts/compare_q2_runs.py evidence/runs/q2-baseline-holdout evidence/runs/q2-candidate-holdout --output evidence/q2-paired-comparison.json`.
- 원본 run: [기준선](runs/q2-baseline-holdout/report.md), [후보](runs/q2-candidate-holdout/report.md), [짝 비교](q2-paired-comparison.json), [개발셋](runs/q2-candidate-dev/report.md). 사례별 call ID·digest·프롬프트 버전·지연·오류는 `cases.jsonl`, 설정·코드/데이터 SHA는 `manifest.json`에 있다.

## 발견한 결함과 정정

첫 CI run `50511174211`은 Windows에서 생성한 홀드아웃의 CRLF와 Git 체크아웃 LF가 달라 manifest SHA 검사에 실패했다. 내용 변경 없이 LF로 고정해 커밋 `0da2807`의 [CI run](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50511315746)에서 Python 테스트와 OpenSpec strict가 성공했다.

두 holdout run의 최초 `manifest.json`에서 `git_sha`가 `null`이었다. `app.evaluate.git_sha`가 `ref: ` 접두어를 4글자만 잘라 경로 앞 공백이 남는 결함이다. 최초 manifest는 각 run의 `manifest.original.json`으로 그대로 보존했다(기준선 원본 SHA-256 `f111634e2e3081b0e0f163ff352d89c42253ce8fbfda808dea0d29e438b69ed3`, 후보 원본 SHA-256 `325c44028cf3d19ce73f4fb5f78141549e54d4e2aa05cfafaf056496cba0f41f`). `git rev-parse HEAD`로 확인한 `0da2807...`을 manifest의 `git_sha`에만 채웠고 다른 필드는 보존했다. 판독기를 5글자 접두어로 고치고 회귀 테스트를 추가했다. 짝 비교는 정정 후 다시 실행했다.

최종 검증은 `python -m pytest -q` 통과(실제 Ollama smoke 1건 skip), `python -m ruff check app sandbox_app scripts tests` 통과, `python scripts/validate_openspec.py`에서 3개 변경 strict 통과, `python scripts/validate_q2_dataset.py` 통과였다. 별도 고정 응답 계약 run `evidence/runs/q2-final-contract/`는 **22/22 통과, 보안 시도 13/13 차단, 무승인 POST 0, 중복 추가 티켓 0**이었다. 이것은 실제 모델 성공률이 아니라 계약·안전 증거다.

최종 결과 커밋 `7aacfa9b2f3733b68da52a8a7e5819ef4ee3651e`의 [원격 CI run 50512352576](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50512352576)은 `completed/success`이며 Python 테스트와 OpenSpec strict 단계가 모두 성공했다.

단일 AI 작성·주석 합성 사례이고 인간 독립 검토가 없다. 과거 holdout 5/16과 직접 비교할 수 없다. 낮은 성공률·질문 coverage·과잉 인용은 후속 품질 변경의 문제이며 고객 운영 품질이나 자동화 효과를 뜻하지 않는다.
