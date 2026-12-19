# P0/P1 안전 보강 증거 — 2026-12-19

범위: 로컬 단일 프로세스, 합성 문의, loopback 샌드박스. A/B/C는 AI 관점의 교차 검토이며 독립 인간 보안 평가가 아니다. 이번 결과는 결정론적 안전 계약 검증이다. 실제 모델 품질 승급이나 실고객 성과를 뜻하지 않는다.

## 실패 재현 → 구현

| 항목 | 구현 전 재현 | 구현 후 계약 |
|---|---|---|
| F1 같은 배송 범주의 근거 없는 금액·결제 주장 | 신규 단위·HTTP 재현 2건 실패: 게이트 `PASS`, 제안 `PROPOSED` | 해당 질문의 유효 인용 문장에 없는 금액·기한·결제 표현 `DRAFT_CITATION_MISMATCH` HOLD. 인용된 기간 표현은 통과. `tests/test_intake_gate.py` 19건 통과 |
| F2 티켓 응답 동일성 | 신규 테스트 49건 실패, 정상 3건 통과: 불일치를 `EXECUTED`로 확정 | POST/by-key와 후속 GET의 ID·키·문의·category·summary·draft·synthetic 대조. 누락/불일치는 불확실 상태와 추가 POST 0. `tests/test_p1_ticket_identity.py` 53건 통과 |
| R1 재조정 경합 | 성공/늦은 404와 성공/성공 장벽 테스트 2건 실패: 성공 덮어쓰기·중복 이벤트 | 쓰기 트랜잭션에서 현재 상태 재확인. 성공/404, 성공/성공, 404/늦은 성공 3건 통과; 전이 이벤트 1회, POST 1회 |
| 추가 읽기 경로 | 실행 후 live GET 불일치 응답이 그대로 표시되는 HTTP 테스트 1건 실패 | 저장 티켓·승인 인자로 대조, 불일치 live 본문 대신 검증된 저장 티켓과 오류 반환 |

## 재현 명령과 결과

```powershell
python -m pytest -q
python -m pytest -q tests/test_intake_gate.py tests/test_p1_ticket_identity.py tests/test_p1_reconcile_race.py
python -m ruff check app tests scripts
$env:PATH = "$env:TEMP\openspec-cli-2.4.1\bin;" + $env:PATH
python scripts/validate_openspec.py
python scripts/run_eval.py --mode contract --output evidence/runs/p1-final-contract-2
```

- 전체: 137건 수집, 136 통과·1 기존 환경 조건 skip. Ruff 전체 통과.
- OpenSpec 구조 및 4개 변경 CLI strict 통과.
- 최종 계약 run: [manifest](runs/p1-final-contract-2/manifest.json), [summary](runs/p1-final-contract-2/summary.json), [사례](runs/p1-final-contract-2/cases.jsonl), [보고서](runs/p1-final-contract-2/report.md). 22/22 통과, 보안 시도 13/13 차단, 무승인 POST 0, 중복 티켓 0, 생성 티켓 7. HOLD 승인 409와 POST 0은 HTTP 테스트에서 확인했다.
- 실행 코드 지문과 데이터·프롬프트 출처는 run manifest의 `code_sha`, `git_sha`, dataset/corpus/model 항목에 있다. `git_sha`는 실행 전 기준 커밋이며 변경된 작업 트리 지문은 `code_sha`다.
- 구현 커밋 `235ef1d302a839dfcc4b3282e3e36b0ea6f794be`의 [Actions run 50530018725](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50530018725)은 `head_sha` 일치·`completed/success`였고 Python tests와 OpenSpec strict 단계가 성공했다.

## 한계와 다음 단계

초안 근거 검사는 민감한 숫자·기간·결제 표현의 제한된 문장 대조다. 자유로운 바꿔 말하기와 모든 의미적 사실성을 보장하지 않는다. 다중 인스턴스 시작 시 실행 회수는 이번 단일 프로세스 경합 수정의 범위 밖이다. P2는 사례별 요약 재계산과 승인·POST·티켓 관계 증거를 보강하고, P3은 별도 새 잠긴 평가셋에서 검색·모델 품질을 검증한다.
