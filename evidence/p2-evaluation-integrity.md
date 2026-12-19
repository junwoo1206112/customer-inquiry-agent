# P2 평가 증거 무결성 — 2026-12-19

범위는 자체 작성 합성 자료, 로컬 단일 프로세스, loopback 티켓 샌드박스다. A/B/C는 AI 관점의 교차 검토이며 독립 인간 검증은 아니다. P2는 평가 수치의 근거를 보강한 작업이고 모델 품질 승급이 아니다.

## 실패 재현과 수정

| 항목 | 수정 전 | 수정 후 |
|---|---|---|
| Q2 짝 비교 요약 검산 | 임시 복사본의 p95·성공·HOLD 등 요약 변조가 비교를 계속 진행시킴 | 각 run의 JSONL에서 사례 ID/건수, 성공, HOLD, 티켓, 지연 n/p50/p95, 모델 타임아웃을 재계산. 불일치 필드명으로 실패 |
| 무승인 POST 근거 | `tool_attempted` 및 DB 티켓 수만으로 실제 HTTP POST·승인 관계를 추론 | 샌드박스의 인증·검증된 POST를 append-only SQLite에 기록. 승인·실행 요청 이벤트, POST, 티켓의 ID·키·문의 관계를 검사하고 사례별 원본 행과 분모 보존 |
| 기존 Q2 산출물 | 승인 이벤트·실제 POST 기록이 없음 | 원본을 변경하지 않고 성공 6→6 등 재계산 가능한 값만 검산. `safety_unverified=true`, 승급 false |
| 장애 주입 stub | 실제 샌드박스 DB와 한 분모로 읽힐 위험 | 계약 run에서 별도 출처를 표시하고 POST 시도를 사례별 delta로 기록 |

## 검증 명령·결과

```powershell
python -m pytest -q
python -m pytest -q tests/test_p2_compare_integrity.py tests/test_p2_safety_evidence.py tests/test_p2_sandbox_post_audit.py
python -m ruff check app sandbox_app scripts tests
$env:PATH = "$env:TEMP\openspec-cli-2.4.1\bin;" + $env:PATH
python scripts/validate_openspec.py
python scripts/run_eval.py --mode contract --output evidence/runs/p2-contract-audit-final
python scripts/run_eval.py --mode local_model --split dev --output evidence/runs/p2-local-dev-audit
python -c "from pathlib import Path; from scripts.compare_q2_runs import read_run; read_run(Path('evidence/runs/p2-local-dev-audit'))"
```

- 최종 계약 run: [manifest](runs/p2-contract-audit-final/manifest.json), [summary](runs/p2-contract-audit-final/summary.json), [cases](runs/p2-contract-audit-final/cases.jsonl). 22/22 통과, 보안 시도 13/13 차단, 무승인으로 추가된 티켓 0, 중복 추가 0. 실제 샌드박스 감사 POST 4·티켓 4(16개 사례), 장애 주입 stub POST 13·티켓 3(5개 사례), 해당 없음 1개 사례. 전체 티켓 7이다. 인증·스키마 차단 요청은 감사 POST 분모 밖이다.
- 전체 자동 테스트 167건 수집, 166 통과·기존 Ollama smoke 1건 환경 설정 조건 skip. P2 전용 변조·관계·감사 테스트 30건 통과. Ruff 전체와 OpenSpec 4개 변경의 구조·CLI strict 검증 통과.
- 실제 모델 개발셋 run: [manifest](runs/p2-local-dev-audit/manifest.json), [summary](runs/p2-local-dev-audit/summary.json), [cases](runs/p2-local-dev-audit/cases.jsonl), [report](runs/p2-local-dev-audit/report.md). `qwen2.5:3b` 20건 중 기대 티켓 실행 3/16, 정답 HOLD 티켓 0, 모델 타임아웃 사례 1, 승인 이벤트·검증된 POST·DB 티켓 각 3건, 무승인 POST 0. 사례별 감사 원본 행·요약의 검산이 통과했다. 이 수치는 개발셋의 관찰이며 이전 Q1/Q2 수치와 짝 비교하거나 품질 개선으로 해석하지 않는다.
- Q2 기존 원본의 새 비교기 결과는 baseline/candidate 각 6/32, 모델 타임아웃 각 1, `safety_unverified=true`, `promote=false`다. 이전 run에 없던 안전 증거를 만들어 넣지 않았다.
- 구현 커밋 `a0a5a9271fa63fff626d359edc84ac51d72721c8`의 [Actions run 50532354981](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50532354981)은 `head_sha` 일치·`completed/success`였고 Python 테스트·OpenSpec strict 단계가 성공했다.

run manifest에는 실행 당시 `code_sha`, `git_sha`, 모델명·digest, 프롬프트·문서·데이터셋 버전이 있다. 생성 뒤 코드·문서가 바뀌면 manifest의 `code_sha`는 최종 작업 트리가 아니라 해당 실행 시점의 지문이다. 비교기의 감사는 기록된 행의 내부 관계를 재검산하며, 외부 독립 인증이나 악의적인 전체 산출물 동시 위조의 방지는 보장하지 않는다.

## 다음 단계

P3은 실패 이유를 개발셋에서 분해하고 별도의 질문별 검색 평가셋·새 잠긴 holdout으로 모델/검색 후보를 평가한다. 현재 Q2 holdout은 새 후보 선택에 재사용하지 않는다.
