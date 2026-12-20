# Tasks: audited quality roadmap

이 목록은 계획이다. 기존 Q2의 완료 상태나 수치를 새 기능 완료로 옮기지 않는다. 각 체크는 명시한 증거가 생겼을 때만 닫는다.

## P0 — 계약·재현 고정 (최우선)

- [x] F1 초안의 근거 없는 금액·결제 요구가 현재 PASS인 재현을 HTTP 계약 테스트로 고정한다. 승인·POST 결과도 확인한다.
- [x] F2 POST/by-key·GET의 ID·키·문의·인자 불일치 장애 주입 테스트를 추가한다.
- [x] R1 동시 재조정 성공/404 교차 장벽 테스트를 추가해 실제 위험과 최종 상태를 확인한다.

완료 증거: 실패 전 테스트 결과와 승인/POST/상태/이벤트 수, 테스트 파일·코드 SHA. R1이 재현되지 않으면 가설로 남기고 이유를 기록한다.

## P1 — 게이트·도구 안전 보강

- [x] 근거 없는 같은 범주 주장에 HOLD를 적용하고 유효한 답변을 불필요하게 막지 않는 반례 테스트를 통과한다.
- [x] 티켓 응답의 ID·멱등키·문의·승인 인자 동일성을 검증하고 불일치는 `EXECUTION_UNCERTAIN`, 추가 POST 0으로 처리한다.
- [x] 성공 뒤 live 티켓 읽기에서도 동일성을 확인해 불일치 본문 노출을 막는다.
- [x] 재조정 상태 재확인·조건부 갱신과 이벤트 중복 차단을 구현하고 동시 조회 교차 테스트를 통과한다.
- [x] 전체 계약 평가에서 무승인 POST 0·중복 티켓 0·HOLD 승인 409, 새 실패 0을 확인한다.

완료 증거: OpenSpec 변경 후 코드, 단위·HTTP·장애 주입 결과, `evidence/` 산출물, 해당 커밋의 CI. 다중 인스턴스는 현재 범위 밖으로 명시한다.

P0/P1 증거: `evidence/p1-safety-implementation.md`, `tests/test_intake_gate.py`, `tests/test_p1_ticket_identity.py`, `tests/test_p1_reconcile_race.py`, 구현 커밋 `235ef1d302a839dfcc4b3282e3e36b0ea6f794be`, 해당 [Actions run 50530018725](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50530018725) `completed/success` (Python tests·OpenSpec strict 성공). 137건 수집·136 통과·1 환경 skip, 계약 평가 22/22·무승인 POST 0·중복 티켓 0.

## P2 — 평가·CI·문서 신뢰성

P2 수용 조건: 기존 Q2 run을 불변으로 두고 JSONL↔요약 변조를 필드별로 거부한다. 새 평가 run은 사례별 승인 이벤트·HTTP POST·DB 티켓 수와 각 분모를 남기며 불일치 시 실패한다.

- [x] 사례별 JSONL과 요약의 성공·지연·HOLD·타임아웃을 재계산하고 불일치 시 승급 중단한다.
- [x] 승인 이벤트·HTTP POST·DB 티켓 수를 대조해 무승인·중복 티켓 판정의 분모와 근거를 보존한다.
- [x] 모든 OpenSpec 변경을 자동 발견해 각 필수 파일·strict 검증을 CI에서 강제하고 새 변경 누락 회귀를 검사한다. (`tests/test_openspec_validation.py` 2건, 커밋 `1ddcd8e`의 Actions run `50528487475` Python·strict 성공)
- [x] README·HANDOFF·원장의 과거/현재 설명을 정리하고 CLI strict 선행 조건을 재현 명령과 일치시킨다. (`evidence/quality-audit-20261219.md`, `python scripts/validate_openspec.py` 4개 valid)

완료 증거: 변조된 요약·신규 변경 누락 회귀 테스트의 실패/정상 결과, 원격 CI run, 문서 링크.

P2 신규 증거: `evidence/p2-evaluation-integrity.md`, 변조·관계·감사 테스트 30건, 전체 167건 중 166 통과·1 조건 skip, 계약 22/22과 실제 모델 개발셋 20건. 구현 커밋 `a0a5a9271fa63fff626d359edc84ac51d72721c8`의 [Actions run 50532354981](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50532354981) `completed/success` (Python·OpenSpec strict 성공). Q2 원본은 안전 증거가 없어 `safety_unverified`이며 승급 불가다.

## P3 — 검색·모델 품질 (안전 보강 이후)

사전 고정 후보: 기본 off인 `grounded_draft` 프롬프트 1종. 새 합성 holdout에서 기준선 대비 기대 티켓 성공 순증 ≥4, 정답 HOLD 전건 HOLD·티켓 0, 무승인 POST·중복 티켓 0, 추가 모델 타임아웃 0, 후보 p95 ≤30초·기준선 1.2배. 실패 시 기본 off. 검색 평가의 정답 top 3 사전 강제 금지.

- [x] 개발셋에서 실패 이유별 분모를 분해하고 질문 분절·검색·인용·초안·명령의 원인을 구분한다. (`python scripts/analyze_p3_dev.py --output evidence/p3-dev-diagnosis.json`, [진단](../../../evidence/p3-dev-diagnosis.json))
- [x] 별도 질문별 검색 평가셋과 질문별 인용 주석을 작성·잠가 recall@3과 질문 단위 적합성을 측정한다. (`python scripts/evaluate_p3_search.py --output evidence/p3-search-evaluation.json`, 검색 22/22·후보 22/75, 실제 모델 인용 15/22·16/25)
- [x] 새 후보의 목표·안전·지연 승급 기준을 평가 전에 고정하고 Q2와 다른 새 holdout에서 같은 조건의 짝 비교를 각 1회 수행한다. (`python scripts/compare_p3_runs.py evidence/runs/p3-baseline-final evidence/runs/p3-candidate-final --output evidence/p3-paired-comparison.json`, 커밋 `99a8ff0`, [결과](../../../evidence/p3-paired-comparison.json))
- [x] 기준 미달이면 후보를 기본값으로 승급하지 않고 실패 사례·한계를 공개한다. ([P3 증거](../../../evidence/p3-search-model-quality.md), 1/16→1/16·순증 0, 기본 off)

완료 증거: 새 데이터 SHA·주석 출처, 모델 digest·프롬프트/코드 SHA, paired 결과, HOLD 티켓 0과 지연·타임아웃 분모. 합성 결과를 실제 고객 성과로 표시하지 않는다.

P3 원격 검증: 첫 커밋 `e0e9845`는 JSONL 줄바꿈/SHA 불일치로 실패했다. LF 고정 커밋 `99a8ff0ffc113d668aedaf1e7a689d9908230046`의 [Actions run 50613934374](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50613934374)는 `completed/success` (Python tests·OpenSpec strict). 최종 paired run은 이 커밋에서 생성했다.

## P4 — 공개 실행 여부 (조건부)

- [x] 선택된 로컬 전용 범위에서 네이티브 외부 바인딩 방지와 Compose loopback 게시 검사, 공개 준비 공백·원격 CI 증거를 `guard-local-exposure` 변경에 남긴다. ([P4 증거](../../../evidence/p4-local-exposure-readiness.md), 커밋 `338ca17`, [Actions run 50616306782](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50616306782) 성공)
- [ ] 사용자가 실제 공개 실행을 별도로 결정할 때 인증·영속성·rate limit·비밀·네트워크 경계의 새 OpenSpec 변경과 검증 계획을 작성한다.

현재 결정: 로컬 전용 노출 방지 구현과 공개 준비 검증. 공개 사이트 카드·영상과 실제 실행 서버를 구분한다. 실제 공개 배포는 이번 완료 조건이 아니다.

## P5 — 로컬 질문별 검색 집중 실험

사용자가 로컬 모델·검색 품질 개선을 선택했다. 후보는 기본 off `FOCUSED_RETRIEVAL` 1종이며, 새 holdout과 승급 기준은 `focus-question-retrieval` 변경에서 관리한다. P3/Q2 공개 holdout은 후보 개발 진단으로만 쓴다.

- [x] P3 실패·질문별 검색셋을 A/B/C로 교차 분석하고 후보 1종과 안전·성공·지연 기준을 사전 고정한다. (`docs/INTERVIEW_LEDGER.md`, `evidence/p5-preregistration.md`)
- [x] 새 합성 holdout·질문 정답·독립성/SHA 검사 후 실제 모델 off/on 각 1회와 짝 검산을 수행한다. (`python scripts/validate_p5_dataset.py`, `python scripts/compare_p5_runs.py evidence/runs/p5-baseline-holdout evidence/runs/p5-candidate-holdout --output evidence/p5-paired-comparison.json`)
- [x] 결과에 따라 기본값 유지/승급을 결정하고 원시 증거·한계·원격 CI를 기록한다. (기본 off, `evidence/p5-focused-retrieval-evaluation.md`, [Actions run 50626478740](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50626478740) 성공)

## P6 — 단일 질문 구조화 출력 실험

사용자는 P5 다음 구현도 같은 방식으로 위임했다. 후보와 평가 게이트는 `constrain-single-question-output` 변경에서 관리하며, Q2/P3/P5 holdout은 개발 진단으로만 쓴다.

- [x] 실제 모델 출력 실패·schema 불일치·타임아웃을 A/B/C로 분해하고 후보와 수용 기준을 고정한다. (`docs/INTERVIEW_LEDGER.md`, `evidence/p6-preregistration.md`)
- [x] 새 holdout SHA와 기본 off 구현·게이트 회귀를 검증한다. (`python scripts/validate_p6_dataset.py`, `python -m pytest -q`)
- [x] 실제 로컬 모델 짝 run·감사 비교·승급 판정·원격 CI·인수 증거를 기록한다. (`evidence/p6-structured-output-evaluation.md`, [Actions run 50630103336](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50630103336) 성공)

## P7 — 복수 질문 모델 대기 진단·제한

사용자가 같은 방식의 다음 구현을 위임했다. 후보·사전 기준은 `bound-multi-question-wait` 변경에서 관리한다. 이전 holdout은 개발 진단으로만 사용한다.

- [x] A/B/C 진단과 개발 자료 스트리밍 계측으로 복수 질문 정체를 분해한다. (`docs/INTERVIEW_LEDGER.md`, `evidence/p7-dev-stream-diagnosis.json`; 원인 확정은 미완)
- [x] 새 holdout 잠금, 기본 off read 제한 구현·HOLD 안전 회귀를 검증한다. (`evidence/p7-preregistration.md`, `python -m pytest -q`)
- [x] 실제 모델 짝 run·감사·기본값 판정·원격 CI·인수 증거를 기록한다. (`evidence/p7-model-wait-evaluation.md`, `evidence/p7-paired-comparison.json`, [Actions run 50666393263](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50666393263) 성공; 기본 off)
