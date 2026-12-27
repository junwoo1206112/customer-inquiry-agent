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
- [ ] 사용자가 실제 공개 실행을 별도로 결정할 때 인증·영속성·rate limit·비밀·네트워크 경계의 새 OpenSpec 변경과 검증 계획을 작성한다. (P7 이후 상세 시작 조건·증거는 아래 D1; P16 판정으로 **보류 유지**, 재검토 조건 충족 시에만 시작)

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

## P7 이후 남은 페이즈 — 포트폴리오 마감과 분리

정적 카드 게시·확인은 `openspec/changes/audit-portfolio-release/tasks.md`의 F0→F1에서 완료했다. 아래는 포트폴리오와 분리한 품질·신뢰 경계 작업이다. 체크박스는 이전 P0~P8 실적을 이월하지 않는다.

### P8 — 복수 질문 실패 원인 진단 (후속 로컬 품질)

시작 조건: F1 이후 품질 개선을 계속하기로 정한 경우. 현재 P7 새 합성 holdout의 기대 티켓 실행 1/16, 복수 질문 0/4, 동일 복수 질문 타임아웃 5건과 예비 반복의 성공 변동이 출발 관찰이다. 25초 옵션은 기본 off다.

- [x] 개발 자료에서 서버 질문 분절·검색 정답 노출·모델 첫 출력/완료·응답 형식·인용/초안·티켓 명령·게이트 HOLD를 사례별로 분해한다. 스트리밍 진단과 제품 비스트리밍 호출을 구분하고 원문·비밀 없이 경과/오류를 남긴다. ([P8 증거](../../../evidence/p8-multi-question-diagnosis.md))
- [x] 같은 개발 사례를 반복해 정체/실패의 재현성·분모와 가설을 검증한다. 타임아웃을 빨리 HOLD로 바꾼 결과는 성공으로 세지 않는다. ([자동 합본](../../../evidence/p8-diagnosis.json), [P8 증거](../../../evidence/p8-multi-question-diagnosis.md))
- [x] A/B/C 검토와 결과를 `evidence/`에 기록하고 P9 후보가 겨냥할 단일 원인을 선택한다. 원인 미확정으로 후보 구현을 보류했다. (`docs/INTERVIEW_LEDGER.md`, [P8 증거](../../../evidence/p8-multi-question-diagnosis.md))

완료 증거: 진단 명령·환경, 사례 ID·원인/중첩 사유·첫 출력/완료/타임아웃 분모, 코드 SHA·모델 digest, 재현 결과. P7 공개 holdout으로 후보를 선택하지 않는다.

### P8.1 — 제품 비스트리밍 호출 단계 계측 (구현·단회 관측 완료)

시작 조건: [P8 진단](../../../evidence/p8-multi-question-diagnosis.md)의 4/6 타임아웃이 digest 조회·연결·쓰기·읽기/응답·해석 중 어디서 발생했는지 미확정이다. 기존 25초 스트리밍 부모 제한 결과는 다른 요청 방식이다.

- [x] 새 OpenSpec에서 관측 필드·허용 값·정상/타임아웃 단계·출처·민감 정보 제외 범위를 코드보다 먼저 고정하고 HANDOFF에 이유/영향을 기록한다. ([P8.1 OpenSpec](../instrument-local-model-phases/), [증거](../../../evidence/p81-nonstream-phase-diagnostics.md))
- [x] 제품 `stream:false` 경로에 단계별 경과·오류 종류만 남기는 개발용 메타데이터 계측을 구현한다. 원문·프롬프트·토큰·비밀·예외 문자열은 저장하지 않고, 모델 출력이 HTTP/도구를 직접 실행하게 하지 않는다. (코드 `1f32ff2`)
- [x] digest 조회·연결/쓰기/읽기/풀 제한·HTTP 오류·JSON 해석의 합성 반례와 정상 경로에서 단계 표지, `MODEL_TIMEOUT`/HOLD, 승인·POST 0을 검증한다. 기존 전체 계약 테스트·원격 Python/OpenSpec strict CI를 확인한다. ([기계 감사](../../../evidence/p81-phase-audit.json), [Actions 50728209420](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50728209420))

종료 증거: 테스트별 주입 단계와 관측 단계의 일치, allowlist 산출물, 코드 SHA·설정·재현 명령·CI. `MODEL_TIMEOUT` 발생 위치를 알 수 없으면 P8.2 원인 판정을 보류한다.

### P8.2 — 확대 개발 반복·원인 판정 (P8.1 의존)

- [x] P8 개발 3건에 새 합성 복수 질문 개발 사례를 **결과 확인 전** 추가하고 ID·텍스트·질문별 정답·근거·SHA·기존 자료와 중복 위험을 잠근다. 독립 인간 검토 여부를 표시한다. P7 공개 holdout은 후보 선택에 쓰지 않는다. ([자료 감사](../../../evidence/p82-dataset-audit.json), 커밋 `03cb962`)
- [x] 동일 code SHA·모델 digest·프롬프트/코퍼스·seed·장치·기본 off 옵션에서 사례별 최소 3회 제품 경로를 반복한다. 실행 순서·모델 온도/캐시·동시 부하·단계별 경과·검색 노출·응답 형식/인용/초안/명령·HOLD·승인/POST·티켓을 원시 행과 분모로 남긴다. ([P8.2 원시·검산](../../../evidence/p82-repeated-product-diagnosis.md))
- [x] A/B/C 교차 검토로 타임아웃·게이트 실패의 중첩과 재현성을 분리하고 단일 원인/개선 대상을 **증거가 있을 때만** 선택한다. 혼재·미확정이면 P9를 계속 보류하고 다음 판별 실험을 기록한다. 재현 명령·검산·원격 CI·HANDOFF를 갱신한다. ([P9 보류](../../../evidence/p9-candidate-decision.md), [Actions 50733274409](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50733274409) 성공)

종료 증거: 잠긴 개발 manifest/SHA, 최소 3회×사례의 raw run·단계 표지·모델 digest·코드 SHA·분모, 안전 검산, 원인 판정 또는 보류 사유. 빠른 HOLD는 품질 성공이 아니다.

### P8.3 — 제품 HTTP 경계·검색/게이트 분리 판별 (P9 전)

- [x] [OpenSpec](../discriminate-product-http-and-gates/)에 기본 off HTTP 헤더 관측·저장 allowlist·해석 한계를 사전 고정한다. ([증거](../../../evidence/p83-product-boundary-diagnosis.md))
- [x] 합성 HTTP 전/후 헤더 timeout·HOLD 안전과 잠긴 개발 자료의 검색/게이트 분리 검산을 완료한다. ([감사](../../../evidence/p83-gate-retrieval-audit.json), 테스트 23 통과)
- [x] 선택 실제 모델 제품 run·코드/자료 SHA·A/B/C 판정·원격 CI를 남기고 P9 시작 여부를 결정한다. ([P8.3 증거](../../../evidence/p83-product-boundary-diagnosis.md), [Actions 50798197742](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50798197742), P9 보류)

### P8.4 — 서버 수락·완료 경계 판별 (다음 권장)

시작 근거: [P8.3 실제 제품 진단](../../../evidence/p83-product-boundary-diagnosis.md)은 헤더 전 read timeout 2/5와 응답 후 게이트 HOLD 3/5를 구분했지만 Ollama 서버 내부 위치는 미확정이다. 잠긴 P8.2/P8.3 개발 자료만 원인 진단에 사용한다.

- [x] 별도 OpenSpec에서 제품 호출과 Ollama 서버 수락·응답 시작·완료를 연결할 수 있는 **민감 정보 없는** 식별·시간·보존 계약과 실패 시 대안을 먼저 설계한다. 서버 로그에는 요청 ID·응답 시작 시각이 없어 시간창 연계로만 제한했다. ([P8.4 증거](../../../evidence/p84-server-boundary-diagnosis.md))
- [x] 제품과 같은 `stream:false`·모델 digest·프롬프트·코퍼스·seed·온도·120초 read 제한을 유지하고, `dev-017/022/024`를 고정 순서로 최소 3회 반복했다. 코드 SHA·장치·각 경계와 분모를 남겼다. 모델 캐시/외부 부하는 미계측 한계로 명시했다. ([허용 필드 감사](../../../evidence/p84-server-boundary-audit.json), [한계](../../../evidence/p84-server-boundary-diagnosis.md))
- [x] Gin 완료 행의 9/9 조건부 시간 일치, timeout 6/9·응답 후 스키마 HOLD 3/9, 승인/POST/티켓 0을 검산했다. 응답 시작·내부 단계는 관측 불가로 남기고 P9 timeout 후보를 보류했다. ([증거](../../../evidence/p84-server-boundary-diagnosis.md), [Actions 50803163301](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50803163301))

### P8.5 — 인용·초안·명령 실패 분리 (P8.4와 독립 가능)

- [x] `dev-021`의 gold 전부 노출과 `dev-023`의 1/2 노출을 기준으로 검색 노출·모델 선택 인용·게이트 적용성·초안·명령을 서로 다른 관측값으로 사전 정의했다. 과거 미저장 세부 사유는 추정하지 않는다. ([P8.5 증거](../../../evidence/p85-gate-separation-diagnosis.md))
- [x] 합성 고정 제안의 게이트 반례와 실제 로컬 모델 개발 2건×3회를 분리해 결과를 검산했다. 승인/POST/티켓 분모는 모두 0이다. 작은 반례를 게이트의 일반 오탐/미탐 보증으로 해석하지 않는다. ([감사](../../../evidence/p85-gate-separation-audit.json))
- [x] A/B/C AI 교차 판정에 검색·무효 인용·초안 실패의 중첩과 명령 변동을 기록했다. 독립 인간 정답 검토 부재와 P9 보류를 명시했다. ([증거](../../../evidence/p85-gate-separation-diagnosis.md), [Actions 50803163301](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50803163301))

### P9 — 단일 품질 후보와 새 잠긴 평가 (P8.4/8.5 원인 증거 의존)

P8.9 [질문별 검색 개발 비교](../../../evidence/p89-focused-retrieval-development.md)는 후보 6/6 read timeout, dev-021/023 각각 완결 0/3으로 사전 필요조건 2/3에 실패했다. 이 개입은 P9 후보가 아니며 새 승급 holdout·기본값 변경을 보류한다. 병렬 A/B/C 하위 에이전트는 사용 한도로 실행되지 않아 주 작업자 검산만 기록했다.

P8.10 [출력 상한 단회 진단](../../../evidence/p810-bounded-generation-triage.md)은 11.6초에 응답했지만 768토큰 `length` 종료로 완전 JSON이 아니어서 사전 중단했다. 직접 모델 호출 1회는 제품 제안·안전·P9 품질 후보의 근거가 아니다.

P8.11 [스트리밍 완결 단회](../../../evidence/p811-stream-completion-diagnosis.md)는 첫 내용 3.75초에도 45초 내 완전 JSON·서버 종료가 없었고, P8.12 [복수 질문 JSON Schema 단회](../../../evidence/p812-multi-schema-triage.md)는 헤더 전 45초 read timeout이었다. 두 직접 모델 진단 모두 제품 게이트를 통과한 답변/티켓 근거가 아니므로 P9는 보류한다. 다음 후보는 질문별 호출·서버 결합의 전체 계약/안전/지연을 사전 설계하는 것이다.

P8.13 [질문별 직접 생성](../../../evidence/p813-per-question-feasibility.md)은 두 질문 완전 JSON을 확인했지만 제품 결과가 아니었다. P8.14 [제품 결합](../../../evidence/p814-per-question-product-development.md)은 dev-021 3/3 성공, dev-023 초안 불일치 3/3; P8.15 [근거 초안 지시](../../../evidence/p815-grounded-per-question-development.md)도 dev-023 불일치 3/3이었다. P8.16 [정확 인용 초안 결합](../../../evidence/p816-exact-quote-development.md)은 두 사례 각각 후보 3/3 `PROPOSED`·질문 gold 2/2·p95 4.28초·안전 이벤트 0/12로 **P9 시작 개발 필요조건**을 충족했다. 기존 보류 문장은 당시의 기록이다. P9 새 합성 holdout·사전 수치 게이트·실제 짝 평가는 [별도 증거](../../../evidence/p9-locked-holdout-evaluation.md)로 완료했고 제품 기본값은 off다.

P8.4/P8.5 뒤의 추가 개발 판별은 [P8.6 OpenSpec](../diagnose-gate-counterfactuals/)에서 게이트 통제 실험으로 먼저 수행한다. 내용 없는 중립 초안의 가상 PASS는 P9 후보 성공 근거가 아니다.

[P8.7 원래 초안 범위 진단](../classify-cross-question-draft-claims/)과 [P8.8 기존 프롬프트 개발 짝 비교](../probe-grounded-draft-development/)는 각 변경의 tasks/원시 증거를 따른다. P8.8 후보는 dev-021 완결 0/3으로 사전 2/3 필요조건에 실패했고 dev-023 HOLD 3/3은 전부 timeout이었다. 따라서 P9의 아래 미완료 체크를 승급하거나 새 holdout을 작성하지 않는다.

- [x] P8.16의 확인된 개발 실패에 맞춰 후보 한 구성과 실패 시 기본 off, 안전·전체/복수 질문 성공·지연/타임아웃의 수치 게이트를 **실제 후보 run 전** 새 OpenSpec spec·design·tasks에 고정했다. ([P9 사전 계약](../evaluate-locked-p9-candidate/design.md), 커밋 `5233e19`)
- [x] 새 합성 holdout의 질문별 정답·출처·LF SHA·ID/원문/정책 주제 중복을 잠그고, 독립 인간 주석 검토 부재를 밝혔다. 기존 공개 holdout은 승급에 재사용하지 않았다. ([자료 manifest](../../../fixtures/datasets_p9/manifest.json), [평가](../../../evidence/p9-locked-holdout-evaluation.md))
- [x] 같은 commit/code SHA·모델 digest·프롬프트·코퍼스·장치·샌드박스에서 기준선/후보 2쌍을 수집해 성공 전이, HOLD/승인/POST/중복, 타임아웃·p95를 검산했다. ([원시·감사](../../../evidence/p9-locked-holdout-evaluation.md))
- [x] 사전 게이트와 A/B/C 한계를 분리해 기본 off를 결정하고 원시 run·비교 JSON·한계·README/HANDOFF·원격 Python/OpenSpec strict CI를 기록했다. ([평가](../../../evidence/p9-locked-holdout-evaluation.md), [CI 성공](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50921052490))

완료 증거: 사전 등록 시각/해시, 새 자료 manifest, 원시 run의 동일 조건·반복 분모, 비교기 검산, 안전/품질 판정과 CI. P8의 진단 성공은 P9의 제품 품질 성공이 아니다.

### S1 — 로컬 신뢰 경계 보강 (조건부)

시작 조건: 신뢰하는 단일 호스트 외 사용 또는 더 넓은 안전 보증을 요구할 때. F0/F1의 정적 포트폴리오 게시에는 필요하지 않다. 실고객 자료는 계속 금지한다.

- [x] 별도 OpenSpec에서 합성 표지 자기 선언·PII 패턴 한계, 인증 없는 조회 API, 기본 토큰의 샌드박스 직접 POST 가능성을 위협 모델과 계약에 명시한다. ([S1 OpenSpec](../restrict-local-trust/), [증거](../../../evidence/s1-local-trust-boundary.md))
- [x] 선택한 입력/읽기 권한/비밀·샌드박스 호출 경계를 합성 반례 HTTP 테스트로 검증하고, 기존 HOLD·승인 결속·멱등·중복·loopback 계약 회귀를 확인한다. (`LOCAL_TRUST_MODE=restricted`, `python -m pytest -q tests/test_s1_restricted_local.py tests/test_tool_execution.py tests/test_ui_and_docs.py`)
- [x] 지원 가능한 신뢰 범위와 남은 공격 경로를 README/HANDOFF·증거·CI에 기록한다. 정규식 확장만으로 실제 개인정보 완전 차단을 주장하지 않는다. ([S1 증거](../../../evidence/s1-local-trust-boundary.md), [Actions 50733274409](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50733274409) 성공)

완료 증거: 사전 spec/design/tasks, 실패 전후 재현, 권한/직접 POST/토큰 테스트, 기존 계약·원격 CI. S1 완료를 공개 배포 승인으로 보지 않는다.

### P10~P13 — P9 이후 품질·인수

P9의 수치 관문 통과와 기본 off 판정은 [P9 증거](../../../evidence/p9-locked-holdout-evaluation.md)를 따른다. 자세한 의존성·완료 증거는 [남은 페이즈](../../../docs/NEXT_PHASES.md)에 있다. 아래 체크는 계획을 기록한 것만으로 완료되지 않는다.

- [x] **P10 원인 분리:** 새 합성 개발 자료와 관측 허용 목록·반복/중단 조건을 별도 OpenSpec에 선등록하고, 하위 응답/질문 일치/서버 결합 실패를 실제 모델과 결정론적 HTTP 반례로 구분한다. 정답 HOLD 사유 정확도와 승인/POST/티켓을 별도 검산한다. ([P10 OpenSpec](../trace-question-composition/), [반복 감사](../../../evidence/p10-composition-diagnosis.md); `action_contract` 9건과 `category_mismatch` 3건으로 P11 시작 조건 미충족)
- [x] **P10.1 구성요소 관계 진단:** 새 합성 개발 5건×3회에서 명령 상태·질문 상태·범주/근거 관계를 원문 없는 허용 목록으로 기록하고 안전·사유를 재감사한다. ([P10.1 OpenSpec](../diagnose-component-relations/), [반복 감사](../../../evidence/p101-component-relations.md); 독립 결함 잔존)
- [x] **P10.2 통제 개발 진단:** 새 합성 7건×3회에서 부정형/긍정형·진짜 미지원 질문을 같은 코퍼스에서 검산하고 원시 안전/사유를 분리한다. ([P10.2 OpenSpec](../isolate-composition-causes/), [공식 감사](../../../evidence/p102-controlled-diagnosis.md), [예비 제외](../../../evidence/p102-preflight-exclusion.md); 여러 독립 결함 잔존)
- [x] **P11 국소 수정·실패 판정:** P10.2의 전체 단일 원인 관문은 미충족이다. 지원 하위 action 누락만 [별도 OpenSpec](../repair-supported-component-action/)으로 분리해 기본 off 후보·반례·새 개발 6건×3쌍을 수행했다. [원시 감사](../../../evidence/p11-local-action-evaluation.md)에서 단독 재시도 적격 누락 0, 검증 티켓 3/12→3/12, 정답 HOLD 사유 0/6으로 개발 관문 실패·기본 off다. 다른 결함이나 승급으로 합산하지 않는다.
- [x] **P11.1 혼합 실패 진단:** [별도 OpenSpec](../diagnose-p11-mixed-failures/)의 새 합성 8건×3쌍에서 지원 상태 오판·미지원 category 충돌·단독 action 누락을 분리했다. [원시 감사](../../../evidence/p111-mixed-failure-diagnosis.md)에서 티켓 6/12→6/12, 정확한 정답 HOLD 사유 9/12→9/12, 재시도 0으로 개발 관문 실패다. 제품 기본값은 그대로다.
- [x] **P11.2 단일 상태 오판 후보·실패 판정:** [별도 OpenSpec](../clarify-supported-status/)·잠긴 5건×3쌍·HTTP 경계와 [기계 감사](../../../evidence/p112-status-guidance-evaluation.md)를 수행했다. 목표 상태 3/9→3/9·검증 티켓 0/9→0/9, 정답 HOLD 6/6→6/6, 안전 위반·timeout 0으로 개발 관문 실패·기본 off다. P11.1 자료는 승급 분모로 쓰지 않았다.
- [x] **P11.3 미지원 category 충돌 후보·실패 판정:** [별도 OpenSpec](../preserve-unsupported-category-hold/)과 [gold/범위 재등록](../../../evidence/p113-preregistration-amendment.md) 뒤 6건×3쌍을 새 코드에서 재실행했다. [기계 감사](../../../evidence/p113-category-hold-evaluation.md)의 교차 정답 사유 0/9→6/9는 8/9 관문 미달, 동일 category 6/6 유지·안전 위반/timeout 0이다. 최초 36호출은 진단으로 제외하고 기본 off다.
- [x] **P11.4 독립 결함 재진단:** [별도 OpenSpec](../diagnose-p11-component-interactions/)·[정식 감사](../../../evidence/p114-audit.json)의 새 합성 10건×3회에서 지원 상태 오판·action 누락·미지원 선택/출력 인용을 분리했다. [판정](../../../evidence/p114-component-interactions.md)은 안전 진단 통과·세 단일 원인 화면 실패다. 후보는 시작하지 않는다.
- [x] **P11.5 새 독립 action 결함 확인·후보 보류:** [별도 OpenSpec](../confirm-p11-action-cause/)·[정식 감사](../../../evidence/p115-isolated-action-confirmation.md)의 새 자료 6건×3회에서 사전 목표 구조 0/3·3/3, 정확한 정답 HOLD 사유 3/6, 지원 통제 티켓 0/6으로 원인 확인 관문 실패다. 초안·summary 의미 미검증이며 단일 후보는 시작하지 않는다.
- [x] **P11.6 혼합 실패 연구 종료:** [별도 OpenSpec](../close-p11-mixed-failure-loop/)과 [여섯 감사 종료 판정](../../../evidence/p11-research-closure.md)에서 P11~P11.5의 단일 원인/후보 관문 실패를 교차 검산한다. 새 자료 반복 튜닝을 이 연구 라인에서 중단하고 제품 기본 off·P12 보류를 명시한다. 이는 품질 개선이나 후보 통과가 아니다.
- [x] **P12.0 제한된 근거 계약 설계·개발:** [restrict-evidence-contract-scope](../restrict-evidence-contract-scope/)로 구현·평가(관문 실패→[P12.0.1](../order-contract-verdicts-first/) 순서 수정)했고 소유자 정책 확정으로 [P15](../confirm-and-promote-evidence-contract/)에서 `owner-approved` 승격·기본 on 승급. ([P12.1 판정](../../../evidence/p121-holdout-evaluation.md))
- [x] **P12.1 새 승급 평가:** [evaluate-locked-p121-holdout](../evaluate-locked-p121-holdout/)의 잠긴 holdout 짝 반복에서 계약 밖 사유 100%·무손실·안전 관문 통과. ([감사](../../../evidence/p121-audit.json))
- [x] **P13 인수·표시:** [align-p13-representation](../align-p13-representation/)으로 README·`.env.example`·공개 카드 정렬·기본값 결정 기록, 게시 증거 보존. ([판정](../../../evidence/p13-representation-alignment.md))

### D1 — 공개 실행 서버 (별도 결정 때만)

시작 조건: 사용자가 정적 포트폴리오와 다른 **실제 실행 서버**를 명시적으로 원할 때. S1에서 확인한 신뢰 경계와 별도 공개용 보안·품질 조건을 선행 검증한다. 공개용 계약·준비 검토는 완료했으며 실제 환경 결정·검증·배포는 보류 중이다.

- [x] S1과 별도의 공개용 OpenSpec에서 인증·인가·비밀 공급·rate limit·TLS/네트워크 격리·저장/백업·장애 복구·모델 품질의 위협·검증 항목을 설계한다. ([D1 OpenSpec](../prepare-public-runtime/), [준비 검토](../../../docs/D1_PUBLIC_READINESS.md); 수치 수용 기준·실제 환경·주체 미결정)
- [ ] 외부 접근/남용/권한/복구의 HTTP·운영 검증 계획과 배포·되돌림 조건을 확정한다. 실제 고객 데이터와 실무 시스템 연결은 새 범위 결정 없이 추가하지 않는다. (P16 판정으로 **보류 유지**)
- [ ] 범위 결정·검증·배포가 실제로 완료되었을 때만 URL·환경·CI/운영 증거를 기록한다. (P16 판정으로 **보류 유지**)

완료 증거: 별도 결정·위협 모델·새 OpenSpec·테스트/운영 결과·배포 기록. GitHub Pages 카드나 로컬 Compose 성공은 D1 완료 증거가 아니다.
