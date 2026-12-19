# Q1 제안 명령 누락 경계 — 2026-12-19

## 변경 전 재현

```powershell
python -c "from tests.test_intake_gate import gate_for,INQUIRY_SHIPPING; from tests.helpers import valid_response; p=valid_response('faq-shipping-001','tracking',category='shipping',question_text=INQUIRY_SHIPPING); p['ticket_action']=None; g=gate_for(INQUIRY_SHIPPING,p); print('BEFORE',g.gate_status,[x['code'] for x in g.reasons])"
```

결과: `BEFORE PASS []`. 이는 새 코드 적용 전의 결정론적 게이트 결과이며 실제 Ollama 결과가 아니다. 이전 실제 모델 holdout은 기대 실행 16건 중 9건이 실행 단계 `NO_TICKET_ACTION`으로 실패했다([기존 보고서](runs/20261215T145000Z_local_model_holdout_final/report.md)).

## 변경 후 증거

동일 입력의 변경 후 출력: `AFTER HOLD ['NO_TICKET_ACTION']`. `tests/test_intake_gate.py::test_pi01_supported_without_ticket_action_holds_before_review`에서 정상 명령은 PASS, 누락 명령은 HOLD, HTTP 승인 409 `GATE_HOLD_BLOCKS_APPROVAL`, 실행 409, SpySandbox POST 0건을 확인했다. 미지원·불확실 질문의 `null`에는 새 이유를 중복 기록하지 않는다.

`python -m pytest -q tests/test_intake_gate.py tests/test_review_approval.py` 통과(25건), `python -m pytest -q` 통과(실제 Ollama smoke 1건 skip), `python -m ruff check app sandbox_app scripts tests` 통과. OpenSpec CLI 2.4.1 strict는 기존 변경과 새 `hold-missing-ticket-action` 변경 모두 `valid`였다.

`$env:PATH = (Join-Path $env:TEMP 'openspec-cli-2.4.1\bin') + ';' + $env:PATH; python scripts/validate_openspec.py`도 구조 검사와 두 변경의 strict 검증을 모두 통과했다. 로컬 CLI는 이전 R0에서 버전·SHA-256을 대조한 공식 Windows 2.4.1 바이너리다. 원격 CI 확인은 별도 기록한다.

원격 커밋 `e40f67860f3873f247485315c9c790ec0b0f9e38`의 [Actions run 50509023374](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50509023374)는 `completed/success`였다. `Run Python tests`와 `Validate OpenSpec strict` 단계가 각각 성공했고 run의 `head_sha`가 해당 커밋과 일치한다. 확장된 `scripts/validate_openspec.py`는 두 변경을 순서대로 strict 검사한다.

`python scripts/run_eval.py --mode contract --output evidence/runs/20261219T_q1_contract` 결과: 고정 fixture 계약 **22/22**, 보안 시도 차단 **13/13**, 무승인 POST **0**, 중복 티켓 **0**. [manifest](runs/20261219T_q1_contract/manifest.json)와 [report](runs/20261219T_q1_contract/report.md)를 보존한다. 이 run은 누락 action의 새 사례를 포함하지 않으므로 위 HTTP 회귀 테스트와 별도 근거다. 모델 품질 지표로 취급하지 않는다.

## 실제 모델 개발셋 관찰

`python scripts/run_eval.py --mode local_model --split dev --output evidence/runs/20261219T_q1_local_model_dev`를 2026-12-19 15:58:33~16:02:45 UTC에 1회 실행했다. [manifest](runs/20261219T_q1_local_model_dev/manifest.json), [summary](runs/20261219T_q1_local_model_dev/summary.json), [원본 report](runs/20261219T_q1_local_model_dev/report.md), 사례별 JSONL을 보존한다. `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, `prompt-v7`, 기존 개발셋 `dataset-2026-12-15.1` 20건, 실제 loopback 샌드박스 HTTP다. run의 `git_sha=null`은 커밋 전 작업 트리 실행을 뜻하며 `code_sha`는 해당 실행 시점의 트리 해시다.

| 관찰 | 값 | 해석 |
|---|---:|---|
| 명령 누락 HOLD 이유 | 9건 / 전체 20건 | 다른 보류 이유와 중복 가능. 모델 누락 자체는 해결되지 않음 |
| 제안 상태 | PROPOSED 6 / HOLD 14 | PASS였지만 실행 불가한 제안을 초기에 HOLD로 명시 |
| 기대 티켓 실행 | 6/16 = 0.375 | 개발셋 1회 관찰, 기존 holdout 5/16과 직접 개선 비교 금지 |
| 정답 HOLD의 티켓 | 0/4 | 샌드박스 생성 0 |
| 질문 coverage | 14/21 = 0.6667 | 모델 품질의 잔여 한계 |

원본 report 표는 `티켓 실행 성공 | N/A | 6/16`으로 잘못 표시했다. 원인은 렌더러가 요약 JSON의 `success_rate` 대신 없는 `value` 키를 읽은 것이다. 원본 run을 수정하지 않고 `app/evaluate.py`를 수정했으며, 양수 분모 6/16→`0.3750`과 분모 0→`N/A`를 `tests/test_evaluation.py::test_local_report_displays_ticket_success_rate_from_summary` 2사례로 확인했다. 이 후속 렌더러 수정은 원본 run manifest의 `code_sha`에 포함되지 않는다.

기존 holdout은 재실행하지 않았다. 이번 변경은 상태·오류 전달의 일관성 개선이며 실제 모델의 티켓 성공률 개선은 입증하지 않는다. 후속 프롬프트/모델/검색 변경의 효과를 주장하려면 새 합성 holdout을 버전·해시로 평가 전 잠그고 기준선과 후보를 같은 조건으로 비교해야 한다.
