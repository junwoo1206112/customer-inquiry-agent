# P7 복수 질문 모델 읽기 대기 평가

## 범위·사전 등록

OpenSpec [`bound-multi-question-wait`](../openspec/changes/bound-multi-question-wait/)과 [사전 등록](p7-preregistration.md)에 따라 기본 off `MODEL_MULTI_READ_TIMEOUT_SECONDS=25` 후보를 구현했다. 서버가 분절한 질문이 2개 이상일 때만 Ollama `/api/chat`의 HTTPX read 비활동 제한을 120초에서 25초로 낮춘다. 모델 출력은 여전히 서버 게이트와 사람 승인 없이 도구를 실행하지 않는다. 제한 도달은 부분 제안 없이 `MODEL_TIMEOUT` HOLD다. HTTPX의 read 제한은 전체 호출의 절대 기한이 아니다.

자료는 AI 보조 작성 한국어 합성 holdout 20건(기대 티켓 16, 정답 HOLD 4, 복수 질문 8)이다. [검증 기록](p7-dataset-validation.json)의 LF SHA-256은 `81883c1f04b4517c2c4141e0e6e9e29887e1bdbc15b56a6720aeba09b155dd7f`이다. 18/20은 과거 합성 정책 정답 섹션을 공유한다. 독립 인간 주석 검토는 없다. [개발용 스트리밍 진단](p7-dev-stream-diagnosis.json)의 25초 첫 청크 0은 제품 비스트리밍 요청의 원인 증거가 아니다.

## 최종 고정 커밋의 짝 평가

평가 커밋 `81046bd8513c888afd70f05012e4f5a936e89a0c`, 코드 SHA `tree-sha256:29baadabe4e8f0d06e9d84857741c0d9d38eb3d89695ae1b1cf6d678c24702f7`, 모델 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, prompt `prompt-v7`, 코퍼스·자료 SHA·장치·seed 42·temperature 0·loopback 샌드박스 동일. Q2/P3/P5/P6 후보는 off, top 3 전체 문의 검색이다. [기준선](runs/p7-final-baseline-holdout/manifest.json)과 [후보](runs/p7-final-candidate-holdout/manifest.json)를 각 1회 실행했고 [자동 비교](p7-paired-comparison.json)가 manifest·정답·검색 기록·승인/POST/DB 관계를 검산했다.

| 지표 | 기준선 120초 | 후보 복수 질문 25초 |
|---|---:|---:|
| 기대 티켓 실행 | 1/16 | 1/16 |
| 복수 질문 기대 티켓 실행 | 0/4 | 0/4 |
| 정답 HOLD / 티켓 | 4/4 / 0 | 4/4 / 0 |
| 모델 타임아웃 | 5/20 | 5/20 |
| 60초 초과 제안 | 5/20 | 0/20 |
| 제안 지연 p95 | 120,394.56 ms | 25,405.47 ms |
| 무승인 POST / 중복 티켓 | 0 / 0 | 0 / 0 |

짝 결과는 양쪽 성공 1, 기준선만 성공 0, 후보만 성공 0, 양쪽 실패 15였다. `p7-hold-012` 단일 질문만 양쪽에서 실행됐다. 복수 질문 타임아웃 5건은 동일 사례였고 후보에서 약 25.4초에 HOLD로 끝났다. 사전 등록한 기계적 게이트는 모두 통과했다. 비교 JSON의 `promote: true`는 **이 기계적 게이트의 통과 표시**이며 제품 기본값을 켰다는 뜻이 아니다. 분류 14/20, 질문 coverage 13/28도 양쪽에서 같았다. 성공이 늘거나 복수 질문 생성이 복구된 증거는 없다.

## 예비 실행·판정

첫 평가 커밋 `2d6ecf9`에서 실행한 [예비 기준선](runs/p7-baseline-holdout/manifest.json)·[예비 후보](runs/p7-candidate-holdout/manifest.json)는 비교기의 manifest 필드명 오류를 고친 뒤 [예비 비교](p7-paired-comparison-preliminary.json)로 판독했다. 비교기 수정 전 run이라 사전 등록의 코드 잠금 조건에 따라 **최종 승급 분모에서 제외**하고 `81046bd`로 두 run을 다시 했다. 예비 짝에서는 기대 티켓 2/16→1/16, 기준선만 성공 1건, 후보만 성공 0건이었다. 이는 단일 반복 판정의 불안정성 신호이며 재현된 후보 손실률로 일반화하지 않는다.

**권장: 기본값 off 유지.** 최종 한 쌍의 사전 게이트는 통과했지만 복수 질문 기대 티켓 성공이 0/4이고, 예비 짝에서는 성공 손실이 있었다. 따라서 이 결과로 25초를 일반 기본값으로 승급하면 품질 비열화가 충분히 검증됐다고 보기 어렵다. 명시적 로컬 실험 옵션으로만 사용하고, 다음 단계에서 복수 질문 생성 정체 원인과 성공률을 먼저 개선한 뒤 별도 잠긴 자료와 반복 실행으로 재검증한다. 실제 고객 성과나 운영 지연 보증으로 해석하지 않는다.

## 재현·검증

```powershell
python -m pytest -q
python -m ruff check .
python scripts/validate_p7_dataset.py
$env:DATASET_DIR='fixtures/datasets_p7'
$env:MODEL_ACTION_RETRY='0'; $env:MODEL_GROUNDED_DRAFT='0'; $env:FOCUSED_RETRIEVAL='0'; $env:MODEL_STRUCTURED_OUTPUT='0'; $env:MAX_RETRIEVAL_HITS='3'
$p7Tag=[DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ')
$p7Base="evidence/runs/p7-recheck-$p7Tag-baseline"
$p7Candidate="evidence/runs/p7-recheck-$p7Tag-candidate"
if ((Test-Path $p7Base) -or (Test-Path $p7Candidate)) { throw 'P7 출력 경로가 이미 존재합니다. 새 태그를 사용하세요.' }
Remove-Item Env:MODEL_MULTI_READ_TIMEOUT_SECONDS -ErrorAction SilentlyContinue
python scripts/run_eval.py --mode local_model --split holdout --output $p7Base
if ($LASTEXITCODE -ne 0) { throw 'P7 기준선 실행 실패' }
$env:MODEL_MULTI_READ_TIMEOUT_SECONDS='25'
python scripts/run_eval.py --mode local_model --split holdout --output $p7Candidate
if ($LASTEXITCODE -ne 0) { throw 'P7 후보 실행 실패' }
python scripts/compare_p7_runs.py $p7Base $p7Candidate --output "evidence/p7-recheck-$p7Tag.json"
```

로컬 전체 테스트와 Ruff 통과. 로컬 OpenSpec 구조 검사는 통과했고 CLI가 설치되지 않아 strict 검사는 원격 CI에서 확인했다. 평가 커밋 `81046bd`의 [Actions run 50666393263](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50666393263)과 문서·증거 반영 커밋 `38a1668`의 [Actions run 50668367119](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50668367119)는 Python 테스트·OpenSpec strict·로컬 노출 검사 모두 성공했다. 이 CI는 실제 Ollama 짝 평가를 실행하지 않는다.
