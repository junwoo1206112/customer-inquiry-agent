# 후속 품질 감사와 페이즈 계획 — 2026-12-19

## 범위와 방법

대상은 현재 `customer-inquiry-agent` 로컬 MVP와 Q2까지의 OpenSpec·코드·합성 평가 증거다. Ouroboros `interview` 로컬 스킬의 Path B로 범위·제약·산출물·검증의 모호성 원장을 사용했다. 이번 환경에 Ouroboros MCP는 없어 세션/Seed는 생성하지 않았다. A(안전·상태), B(모델·평가), C(문서·OpenSpec) AI 읽기 전용 검토를 병렬로 수행하고, 코드·저장된 run·결정론적 호출로 교차 확인했다. A/B/C는 독립 인간 검토가 아니다.

| ID | 판정 | 발견과 교차 확인 | 우선 페이즈 |
|---|---|---|---|
| F1 | **재현된 결함** | `app/gate.py`의 초안 검사는 다른 업무 범주 단어만 탐지한다. 유효 배송 인용에 `배송비는 100만원이며 오늘 반드시 결제해야 합니다.`를 초안으로 넣은 `gate_for`는 `PASS []`였다. 금액·결제 요구는 인용에 없다. A 지적을 주 실행에서 재현했다. | P0 재현, P1 안전 보강 |
| F2 | **코드상 검증 누락** | `app/sandbox_client.py`는 `ticket_id`가 있는 200/201을 성공으로 본다. `app/service.py`는 후속 GET `success`만 확인해 POST/by-key 티켓과 GET 본문의 ID·키·문의·인자를 대조하지 않는다. 악성 응답 주입의 실제 최종 상태는 P0 테스트로 확인한다. | P0 재현, P1 안전 보강 |
| R1 | **경합 가설** | `reconcile()`는 상태를 읽고 HTTP 조회 뒤 상태 조건 없는 UPDATE를 한다. 성공/404 응답이 교차하면 완료 상태를 덮을 가능성이 있다. 동시 장벽 재현은 아직 없다. | P0 재현, P1 조건부 수정 |
| R2 | **범위 조건부 가설** | 서비스 시작 시 모든 `EXECUTING`을 회수한다. 같은 DB의 다중 프로세스라면 살아 있는 실행까지 회수할 수 있지만 현재 로컬 단일 프로세스 범위 밖이다. | 공개/다중 인스턴스 착수 전 |
| M1 | **실측 한계** | Q2 새 합성 holdout에서 티켓 실행 6/32→6/32, 재제안 8건 추가 성공 0, p95 3,615.69→4,907.16 ms. 재제안 기본 off 유지. | P3, 새 평가셋 필수 |
| M2 | **측정 한계** | `app/evaluate.py`는 사례별 허용 섹션과 `valid`로 인용 적합을 계산한다. 질문별 의미 지지까지 세지 않는다. Q2 검증기는 정답 근거의 top 3 검색 포함을 요구하므로 이 집합으로 검색 누락률을 추정할 수 없다. | P2 지표 설계, P3 별도 검색 평가 |
| V1 | **재현된 검증 공백** | `scripts/compare_q2_runs.py`는 summary p95를 사례별 결과와 대조하지 않는다. 임시 복사본의 후보 p95를 `1`로 바꾸면 지연 게이트가 `true`가 됐다. 원본 증거 파일은 바꾸지 않았다. | P2 평가 도구 |
| V2 | **통제 공백, 이번에 일부 해결** | 이전 검증기는 3개 변경을 고정 목록으로 실행했다. 새 변경 자동 발견·필수 파일 점검·CLI strict와 회귀 테스트를 추가했다. 현재 4개 변경의 CLI strict는 통과했으며 원격 CI 확인 전에는 완료로 표시하지 않는다. | P2 |
| D1 | **문서 불일치, 이번에 정정** | README의 Q1 전 `PASS→409` 설명이 현재 동작처럼 읽혔다. HANDOFF 상단의 Q2 누락, 원장의 과거 Compose/공개 결정 표현, CLI 조건도 정정했다. | P2 |

## 검증 명령과 결과

- 결함 F1: `python -c "from tests.test_intake_gate import gate_for,INQUIRY_SHIPPING;from tests.conftest import valid_response;r=valid_response('faq-shipping-001','tracking',category='shipping',question_text=INQUIRY_SHIPPING);r['draft']='배송비는 100만원이며 오늘 반드시 결제해야 합니다.';g=gate_for(INQUIRY_SHIPPING,r);print(g.gate_status,[x['code'] for x in g.reasons])"` → `PASS []`.
- 검증 공백 V1: 기준선·후보 run을 읽고 임시 디렉터리에 복사한 후보 `summary.json`의 p95만 `1`로 바꿔 `compare()`를 호출 → `candidate_p95_ms=1`, `candidate_p95_le_30s_and_1_2x=True`. 임시 디렉터리는 삭제했다.
- `python -m pytest -q` 통과(실제 Ollama smoke 1건 skip), `python -m ruff check app sandbox_app scripts tests` 통과, `python scripts/validate_openspec.py`에서 4개 변경 모두 CLI strict 통과, `python scripts/validate_q2_dataset.py` 통과, `git diff --check` 통과. 새 변경 자동 발견의 누락/정상 회귀 2건도 전체 pytest에 포함된다. 이 감사는 실제 Ollama를 재호출하지 않았고 새로운 모델 품질 수치를 만들지 않았다.
- 커밋 `1ddcd8e641a5fd0365609376cc55ccb1d19f1293`의 [GitHub Actions run 50528487475](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50528487475)는 `head_sha` 일치·`completed/success`이며 `Run Python tests`와 `Validate OpenSpec strict`가 각각 성공했다.

## 결정과 인수

계획의 단일 실행 순서는 `openspec/changes/harden-quality-evidence/tasks.md`다. P0·P1을 먼저 수행하고, P2의 검증 신뢰성을 갖춘 뒤 P3의 새 평가에서 품질을 판단한다. F1을 단순 키워드 금지 목록만으로 일반적 의미 검증 완료라고 주장하지 않는다. Q2 holdout은 후속 모델 튜닝에 재사용하지 않는다. P4 공개 실행은 별도 사용자 결정이 있어야 착수하며 실고객 자료·실무 시스템은 계속 제외한다.
