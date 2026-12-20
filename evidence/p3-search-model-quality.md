# P3 검색·모델 품질 평가 — 2026-12-20

## 사전 조건과 실행

- 범위·승급 기준: [`p3-preregistration.md`](p3-preregistration.md), OpenSpec `harden-quality-evidence` spec/design/tasks. 실행 전 잠근 질문셋 25개, 새 holdout 20건(티켓 기대 16, 정답 HOLD 4). 기존 Q2 holdout을 후보 선택에 재사용하지 않았다.
- 최종 holdout SHA-256 `d06cc1e9614072299dc0ef1795d7450e26bca5c91e2a379e7d0253e62af38d7d`. 코드 SHA `tree-sha256:4f7db39b91fb5ce29b37db1818614d8dac13b59aaf0241ccdc0404c742d73260`, 실행 커밋 `99a8ff0ffc113d668aedaf1e7a689d9908230046`. 모델 `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`. 온도 0, seed 42, 같은 장치·코퍼스 지문·샌드박스 조건이다.
- 기준선 `prompt-v7`/`MODEL_GROUNDED_DRAFT=0`, 후보 `prompt-v7+grounded-draft-v1`/`MODEL_GROUNDED_DRAFT=1`; 두 실행 모두 `MODEL_ACTION_RETRY=0`. 프롬프트 SHA는 각 [`manifest`](runs/p3-baseline-final/manifest.json)와 [후보 manifest](runs/p3-candidate-final/manifest.json)에 있다. 같은 커밋에서 각 1회 실행했다.
- 첫 커밋 `e0e9845`에서는 Windows 작업 트리와 Git 체크아웃의 holdout 줄바꿈 차이로 원격 SHA 검사가 실패했다. 그 [기준선](runs/p3-baseline-holdout/report.md)·[후보](runs/p3-candidate-holdout/report.md) 실행 쌍은 환경 오류 기록으로만 보존하고 판정에서 제외했다. LF 규칙·manifest SHA를 수정한 `99a8ff0`에서 양쪽을 다시 실행했다. 문항·정답·승급 게이트는 변경하지 않았다.

## 검색·진단

- [P2 개발셋 진단](p3-dev-diagnosis.json): 실행 기대 16건 중 13건 실패. 중복 사유는 초안/인용 불일치 8, 티켓 명령 누락 6, 질문 상태 불일치 3. 검색 정답 노출 18/18은 해당 개발셋·현재 코퍼스 재현에 한정된다. 원시 초안이 P2 산출물에 없어 일부 원인은 게이트 사유로 추론했다.
- 별도 [질문별 검색 평가](p3-search-evaluation.json): 답변 가능한 22문항에서 정답 섹션 recall@3 **22/22**. top 3 후보 전체의 정답 섹션 적합성은 **22/75**(25문항×3). 지원 불가 2문항과 정책 충돌 1문항은 recall 분모에서 제외했다. 정답의 top 3 노출을 셋 작성 조건으로 요구하지 않았다. 이 수치는 모델이 선택한 인용이 아니다.

## 최종 짝 비교

| 지표 | 기준선 | 후보 |
|---|---:|---:|
| 기대 티켓 실행 | 1/16 | 1/16 |
| 정답 HOLD 상태·티켓 0 | 4/4 | 4/4 |
| 실제 모델 선택 질문 인용 적합성 | 15/22 | 16/25 |
| 초안/인용 불일치 HOLD 사유 | 10 | 9 |
| 티켓 명령 누락 HOLD 사유 | 9 | 8 |
| 모델 타임아웃 | 0/20 | 0/20 |
| 제안 p95 | 3180.13 ms | 3079.44 ms |
| 무승인 POST / 중복 티켓 | 0 / 0 | 0 / 0 |

짝 전이는 양쪽 성공 0, 후보만 성공 1(`p3-hold-008`), 기준선만 성공 1(`p3-hold-013`), 양쪽 실패 14이다. 후보의 순증은 **0건**으로 사전 기준 ≥4에 미달한다. [`p3-paired-comparison.json`](p3-paired-comparison.json)의 manifest·case·summary 관계와 안전 감사 행 검산은 통과했고, 안전·타임아웃·지연 게이트는 모두 통과했다. **후보 승급 실패, `MODEL_GROUNDED_DRAFT` 기본 off 유지.** 인용 적합성도 비율상 15/22에서 16/25로 낮아졌다. 사유 집계는 한 사례에 여러 사유가 겹치므로 합계를 실패 사례 수로 해석하지 않는다.

## 재현과 한계

```powershell
python scripts/validate_p3_dataset.py
python scripts/evaluate_p3_search.py --output evidence/p3-search-evaluation.json
$env:DATASET_DIR='fixtures/datasets_p3'; $env:MODEL_ACTION_RETRY='0'; $env:MODEL_GROUNDED_DRAFT='0'; python scripts/run_eval.py --mode local_model --split holdout --output evidence/runs/p3-baseline-final
$env:MODEL_GROUNDED_DRAFT='1'; python scripts/run_eval.py --mode local_model --split holdout --output evidence/runs/p3-candidate-final
python scripts/compare_p3_runs.py evidence/runs/p3-baseline-final evidence/runs/p3-candidate-final --output evidence/p3-paired-comparison.json
```

위 명령은 이미 존재하는 출력 경로를 자동으로 다른 이름에 기록한다. 실험 재현 시 출력 경로를 새로 지정하고 단일 실행 쌍을 판정한다. 평가셋·주석은 AI 보조 작성 합성 자료이며 독립 인간 검토가 없다. 20건 단일 seed·로컬 모델 결과를 실제 고객 성과나 일반화 성능으로 해석할 수 없다. 원시 [기준선](runs/p3-baseline-final/report.md)과 [후보](runs/p3-candidate-final/report.md) 보고서 및 JSONL 사례를 보존한다.
