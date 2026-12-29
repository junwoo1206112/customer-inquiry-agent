# 인수인계 및 작업 기록

**P19 과잉 HOLD 분리 진단 (2026-12-30):** [읽기 전용 진단](../evidence/p19-overhold-followup-20261230.md)과 [OpenSpec](../openspec/changes/p19-overhold-followup-20261230/)에서 동일 8건의 두 반복 중 002·003을 별도 실패 경계로 확인했다. 002는 유효 JSON의 계약 지원 상태 불일치, 003은 범주 불일치 후 수리 실패다. 모델 재호출·제품 코드·기본값 변경은 없으며 새 후보는 별도 잠긴 자료와 안전 관문을 먼저 요구한다.

**포트폴리오 자체 평가 결정 (2026-12-28):** [범위 결정](../evidence/portfolio-self-evaluation-decision-20261228.md)과 [OpenSpec](../openspec/changes/portfolio-self-evaluation-scope/)에 따라 독립 인간 검토는 포트폴리오 제출 필수 단계가 아니다. P150은 검토 우선 미소비로 남기며, 현재 공개 성능은 P14.1의 자체 합성 자료에만 귀속된다. 범용 평가 경로의 복사본 잠금 회귀를 보강했다.

**마감 재점검 (2026-12-28):** [최신 점검](../evidence/final-readiness-recheck-20261228.md)에서 P17 실행 기본값·전체 회귀·OpenSpec strict·원격 CI를 확인했다. 공개 시연 페이지에 남았던 “최신 P7” 표기를 사이트 커밋 `d73627b`에서 과거 P7·이후 P14.1 구분으로 고치고, 공개 HTML·JS·영상 링크를 재조회했다. README·PROJECT_STATE·NEXT_PHASES의 낡은 현재 상태 표현도 정정했다. **로컬 합성 데모와 정적 포트폴리오의 마감은 가능**하며, 공개 실행 서버·실고객 품질·독립 인간 gold 검토는 범위 밖 또는 미수행 상태다.

**현재 인수 시작점:** [PROJECT_STATE](PROJECT_STATE.md)에 동작 범위·종결 상태·재검토 조건·재현 명령·진실 원천을 한 화면으로 모았다. 이 문서의 아래 날짜별 기록은 당시 의사결정의 역사다. 과거 문단의 “다음 단계”가 충돌하면 [최신 NEXT_PHASES](NEXT_PHASES.md)와 후속 OpenSpec tasks를 따른다. P12~P16이 완결됐고 계약(`owner-approved`)·수리가 기본 on이다. 프로젝트는 종결 상태며 새 작업은 재검토 조건이 성립할 때만 시작한다.

**P12.0.1 결과·판정 (2026-12-27):** [사전 등록 커밋 `cb1749a`](../evidence/p1201-preregistration.md)의 잠금 아래 예열 1회·기준선 3회·후보 3회 36제품 호출을 실행하고 [기계 감사](../evidence/p1201-audit.json)로 판정했다. 잠금 일치·안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·timeout 0·p95 5187.32ms)·기준선 계약 사유 0·**계약 판정 관문(계약 밖 gold 질문 5개의 `OUT_OF_EVIDENCE_CONTRACT` 매 반복 100%)을 모두 통과**했다. 이번 자료의 004·005는 전 호출 `MODEL_INVALID_JSON` 조기 반환임에도 후보 3회 모두 계약 밖 사유를 수령해 P12.0의 게이트 순서 결함 수정이 실제 제품 경로에서 검증됐다. PROPOSED·티켓는 양쪽 모두 001·003·006으로 무손실이었다. 기본 off·정책 미결정 유지, 원시 run은 `evidence/runs/p1201-*`에 보존한다. [판정 문서](../evidence/p1201-gate-order-evaluation.md)와 [페이즈 목록](NEXT_PHASES.md)의 P12.1(새 holdout 짝 평가)이 다음 작업이다.

**P13 결과·기록 (2026-12-27):** [P13 OpenSpec](../openspec/changes/align-p13-representation/)에 따라 README 결과 표에 [P12.1 대표 행](../evidence/p121-holdout-evaluation.md)을 추가하고 `.env.example`에 계약 flag를 문서화했으며 `tests/test_p13_docs.py`로 문서 정합성을 기계 고정했다. 기본값은 **off 유지**를 결정 기록했다(정책 미결정·모델 `MODEL_INVALID_JSON` 6/8 병목·소표본 근거, 설치·업그레이드·되돌림 검증 불요). 공개 카드는 커밋 `b0e5772`(카드 갱신)·`13cbf56`(캐시 무효화)로 게시하고 공개 화면 DOM·링크·콘솔 0을 [게시 증거](../evidence/p13-portfolio-publication.md)에 기록했다(스크린샷은 데스크톱 앱 창 가시성 제약으로 미취득, 한계 명시). 프로젝트 저장소의 제품 코드·기본값·계약 파일은 불변이다.

**P12.1 결과·판정 (2026-12-27):** [사전 등록 커밋 `231e16e`](../evidence/p121-preregistration.md)의 잠금 아래 예열 1회·기준선/후보 짝 반복 2회(32 제품 호출)를 실행하고 [기계 감사](../evidence/p121-audit.json)로 판정했다. 잠금 일치·안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·timeout 0·p95 4771.63ms)·기준선 계약 사유 0·계약 판정(계약 밖 gold 질문 7개의 `OUT_OF_EVIDENCE_CONTRACT` 양 반복 100%)·**성공 무손실**(기준선 PROPOSED gold 사례 001의 후보 PROPOSED·티켓 유지)을 모두 통과했다. 모델이 6/8 사례에서 양쪽 동일하게 `MODEL_INVALID_JSON`을 냈고 이 병목이 계약이 아닌 모델 출력 안정성으로 분리 관측됐다. 기계 관문 통과를 기본값 승급으로 해석하지 않고 정책 미결정·모델 품질·소표본 근거로 off를 유지하며 [P13 결정 입력](../evidence/p121-holdout-evaluation.md)으로 기록했다. holdout은 소비됐고 원시 run은 `evidence/runs/p121-*`에 보존한다.

**마감 감사 원격 검증:** 마감 감사 커밋 `1391c49`의 [Actions 52144076287](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52144076287)에서 Python 전체 테스트·Compose 노출 검사·OpenSpec strict가 성공했다. 이것이 프로젝트 종결 시점의 최종 CI 증거다.

**P18 실제 모델 시연·범위 구분 (2026-12-28):** [녹화 스크립트](../scripts/record_p18_real_demo.py)로 실제 로컬 Ollama `qwen2.5:3b` 제안→게이트→승인→실제 샌드박스 티켓 POST·GET→상충 HOLD→승인 차단의 80.7초 완결 흐름을 녹화했다([매니페스트](../evidence/p18-real-demo.json): 5개 HTTP 검증 통과). 영상은 제품 저장소 `docs/media/p18-real-demo.webm`에 보존하고 카드 저장소 `13d9817`로 재생 페이지(`customer-inquiry-real-demo.html`)를 게시했다. 카드를 실제 모델 중심으로 재작성하고 링크 4종(실제 모델 시연·fixture 시연·P14.1 평가·알려진 한계)으로 실측 범위·fixture 점수·범위 밖(실제 고객·공개 서버·외부 LLM API)을 구분했다. 공개 화면 DOM·링크·콘솔 0 검증은 [게시 증거](../evidence/p18-real-demo-publication.md)에 있다.

**P17 원격 검증:** 커밋 `14e3d99`의 [Actions 52150996769](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52150996769)에서 Python 전체 테스트·Compose 노출 검사·OpenSpec strict가 성공했다. 정정 커밋 없이 한 번에 통과했다.

**P17 from_env 기본값 결함 수정 (2026-12-28):** 소유자 검토가 보고한 두 결함을 교차 검증으로 확인·수정했다. ①`Settings.from_env()`의 `_env_bool` 호출 2곳이 기본값 인자 없이 호출되어 환경변수 미설정 시 계약·수리가 False로 뒤집혔던 것을 명시적 기본값 True로 수정했다([P17 OpenSpec](../openspec/changes/fix-promoted-flag-from-env-defaults/)). 동작 기반 테스트(미설정 on·`=0` off·게이트웨이 팩토리 계약 적용)로 교체한 테스트와 **실행기 실측**(환경변수 미설정 부팅 → health 200 → 계약 밖 문의 `REASONS: QUESTION_UNSUPPORTED,OUT_OF_EVIDENCE_CONTRACT`)으로 검증했다. 소스 문자열 검사만 하던 기존 테스트 결함도 함께 고쳤다. ②NEXT_PHASES 하부 시작 순서를 종결 상태로 재작성하고 후속 tasks의 P12.0·P12.1·P13을 증거 링크와 함께 체크, D1 조건부 3건에 P16 보류 주석을 추가했으며 문서 정합성 테스트를 양방향으로 보강했다. 결함 기간에 안전 경계는 그대로 작동했고(기능 off일 뿐), 환경변수를 명시 설정한 기존 감사 run은 영향이 없다.

**포트폴리오 마감 감사 (2026-12-28):** 마감 전 전면 감사에서 이상 2건을 발견·수정했다: ①`AGENTS.md`가 "P12.0 대기 단계"로 멈춰 있던 것을 종결 상태·재검토 조건·새 진실 원천 목록으로 갱신했다. ②`docs/D1_PUBLIC_READINESS.md`에 낡은 "제품 기본값 off" 문맥이 남아 있어 P16 갱신 문단(보류 유지·기본 on·기술 관문 미충족)을 추가했다. 또한 세션 이전 파일의 ruff 경고 3건(imports 정렬·`datetime.UTC`)을 자동 수정해 `python -m ruff check app sandbox_app scripts tests` 전체 클린을 확보했다. `python -m pytest -q` 전체 통과, `python scripts/check_local_exposure.py` 통과, OpenSpec CLI 2.4.1 strict **48개 변경본 전부 valid**, 공개 카드 라이브 렌더링·링크·콘솔 0 재확인, Git 추적에 비밀·DB 파일 없음, P12~P16 tasks 미완료 체크 0건. 남은 구현은 없으며 재검토 조건(공개 배포 재요청·검토자 확보·구현 경계 변경)만 존재한다.

**P16 원격 검증:** 커밋 `536eb22`의 [Actions 52142731933](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52142731933)에서 Python 전체 테스트·Compose 노출 검사·OpenSpec strict가 성공했다. CI는 실제 Ollama 모델 평가를 실행하지 않는다.

**P16 최종 결정 기록 (2026-12-28):** 소유자가 남은 결정 3건을 권장 방향 위임했다([원장](INTERVIEW_LEDGER.md)). [P16 OpenSpec](../openspec/changes/record-final-decisions-and-limits/)에 따라 ①D1 공개 배포 보류 유지(미충족 관문 = 재검토 조건) ②독립 gold 검토 미도입 + [검토 프로토콜](INDEPENDENT_REVIEW_PROTOCOL.md) 준비("준비됨, 수행되지 않음, 검토자 미확보" 명시) ③모델 능력 경계 수용 + [통합 한계 문서](KNOWN_LIMITS.md)(관측 실패 수치·흡수 구조·해소 조건)로 종결했다. 제품 동작·기본값·카드는 불변이며 문서 정합성 테스트를 커밋 전에 동기화했다. 재검토 조건(공개 배포 재요청·검토자 확보·구현 경계 변경)이 성립할 때만 별도 OpenSpec으로 새 라인이 시작된다.

**P15 원격 검증:** P15 커밋들(`61a72a0` 승급·`1a78514` 게시 기록)의 [Actions 52139989651](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52139989651)에서 Python 전체 테스트·Compose 노출 검사·OpenSpec strict가 성공했다. 커밋 전 전체 검증(strict·pytest·needle 동기화)을 먼저 통과해 정정 커밋 없이 한 번에 완료했다. CI는 실제 Ollama 모델 평가를 실행하지 않는다.

**P15 정책 확정·계약 승급 기록 (2026-12-27 확정·2026-12-28 기록):** 소유자가 "진행"으로 인터뷰 3건을 확정했다([원장](INTERVIEW_LEDGER.md)): 5개 바인딩 유지·"사람 검토 필요한 범위 밖" 표현 유지·quote 초안 인정. [P15 OpenSpec](../openspec/changes/confirm-and-promote-evidence-contract/)에 따라 계약 파일 `policy_status`를 `owner-approved-2026-12-27`로 승격(`approval_ref`로 원장 기록 연결), 로더 허용 상태를 확장했으며 바인딩 내용은 불변이다. `RESTRICTED_EVIDENCE_CONTRACT` 기본값을 **on**으로 승급했다(P12.1·P14.1 관문 근거, P14.2와 동일하게 새 평가 없이 진행). 계약 파일 지문 변화에 맞춰 검증기 테스트의 지문 단정을 결정론 판정 맵 불변량으로 교체했고, `make_settings`에 명시적 off를 고정해 기존 테스트 기대를 보존했으며, 커밋된 기본값(계약·수리 on)·승인 상태는 문서 정합성 테스트가 검증한다. 되돌림은 `RESTRICTED_EVIDENCE_CONTRACT=0`(및 수리 `MODEL_COMPONENT_REPAIR=0`)이다. 남은 사람 결정은 D1 공개 배포·독립 gold 검토·모델 능력 경계 세 가지다.

**P14.2 원격 검증:** 승급 커밋 `64ae7b9`는 [Actions 52116821599](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52116821599)에서 문서 needle 동기화 전 커밋으로 **실패**했고, needle 정정 커밋 `a3015be`가 [Actions 52117227137](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52117227137)에서 전 단계 성공했다. 실패 run도 보존하며 최종 상태는 `a3015be` 기준 성공이다.

**P14.2 승급 기록 (2026-12-27):** P14·P14.1 두 독립 관문 통과에 근거해 [P14.2 OpenSpec](../openspec/changes/promote-component-repair-default/)으로 `MODEL_COMPONENT_REPAIR` 기본값을 on으로 승급했다. 기본 off를 암묵 사용하던 테스트 6곳에 명시적 `model_component_repair=False`를 고정했고 `.env.example`에 기본값·되돌림(명시적 `=0`)을 문서화했으며 기본 on 상태의 `python -m pytest -q` 전체 통과로 회귀를 검증했다. 계약(`RESTRICTED_EVIDENCE_CONTRACT`)은 정책 미결정으로 기본 off 유지다. 승급은 실제 고객 품질 개선 주장이 아니다.

**P14.1 결과·판정 (2026-12-27):** [사전 등록 커밋 `72d7e8c`](../evidence/p141-preregistration.md)의 잠금 아래 예열 1회·기준선/결합 후보 짝 반복 2회(32 제품 호출)를 실행하고 [기계 감사](../evidence/p141-audit.json)로 **전 관문 통과**를 판정했다: 잠금 일치·안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·timeout 0·p95 8854.91ms)·기준선 수리·계약 활동 0·계약 판정(계약 밖 gold 7개 사유 100%·계약 내 무손실)·성공 무손실·완결 순감소 `MODEL_INVALID_JSON` 4/8→3/8. 수리 4회 중 1회 회복(006 정상 게이트 HOLD), 3회 `repair_invalid`. 기본값 불변, 다음은 [P14.2](NEXT_PHASES.md) 수리 기본값 승급 검토(별도 변경·테스트 영향·되돌림 검증 포함)다. holdout은 소비됐고 원시 run은 `evidence/runs/p141-*`에 보존한다.

**P14 원격 검증:** 판정 커밋 `ba95f78`은 [Actions 52113533938](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52113533938)에서 문서 needle 불일치로 **실패**했다(커밋 시점 테스트 실패 반영). 후속 커밋 `c64f94d`가 needle을 P14 문구로 정정해 [Actions 52113947602](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52113947602)에서 전 단계 성공했다. 실패 run도 증거로 보존하며 최종 상태는 `c64f94d` 기준 성공이다.

**P14 결과·판정 (2026-12-27):** 사용자의 ①·② 권장 방향 위임에 따라 [P14 OpenSpec](../openspec/changes/repair-failed-question-components/)으로 실패한 질문 컴포넌트의 1회 유계 수리 재시도(기본 off `MODEL_COMPONENT_REPAIR`, 고정 교정 문구·전체 교체·재결합 검증)를 구현하고, 새 잠긴 합성 6건(`fixtures/datasets_p140/`)×기준선/후보×3회(사전 등록 커밋 `5a2e02d`)을 평가해 [기계 감사](../evidence/p140-audit.json)로 **관문 통과**했다: 완결 순감소 `MODEL_INVALID_JSON` 5/6→3/6, 무손실, 안전 전 항목, p95 최대 10448.59ms. 수리 5회 중 2회 회복(003 완결·005 정상 게이트 HOLD), 3회 `repair_invalid`. 감사 전 manifest 라벨 결함(prompt_version 접미사)을 발견해 P10.2 선례로 예비 6 run `p140-preliminary-*` 제외·보존, 정정 커밋 `136b1fc`, 전 run 공식 재실행했다. 기본 off 유지, 다음은 [P14.1](NEXT_PHASES.md) 수리+계약 결합 후보 holdout 평가다. 원시 run은 `evidence/runs/p140-*`에 보존한다.

**P13 원격 검증:** P13 기록 커밋 `4762876`은 [Actions 52109346288](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52109346288)에서 문서 정합성 테스트 needle 불일치로 **실패**했다(커밋 시점에 테스트가 실패 상태였던 것을 그대로 반영). 후속 커밋 `55498bc`가 needle을 최종 문구로 정정해 [Actions 52109623560](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52109623560)에서 전 단계 성공했다. 실패 run도 증거로 보존하며 최종 상태는 `55498bc` 기준 성공이다.

**P12.1 원격 검증:** 결과 커밋 `1bbedad`의 [Actions 52105532077](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52105532077)에서 Python 전체 테스트·Compose 노출 검사·OpenSpec strict가 성공했다. CI는 실제 Ollama 모델 평가를 실행하지 않는다.

**P12.1 착수 이유·영향 (2026-12-27, 모델 호출 전):** 사용자가 P12 페이즈 완결을 같은 방식으로 일괄 위임했다. [P12.1 OpenSpec](../openspec/changes/evaluate-locked-p121-holdout/)에 새 합성 holdout 8건(`fixtures/datasets_p121/`, 과거 367행 중복 0, 계약 내 gold 9·계약 밖 gold 7의 결정론 판정 호출 전 확정)과 성공 무손실·사유·안전 관문을 결과 전에 고정했다. 잠금 전 검증 단계에서 002의 검색 top1이 gold가 아닌 문안 결함을 발견·수정했다("환불 기간" 문안, 결과 열람 전). 평가 전용 변경으로 제품 코드·기본값은 불변이다.

**P12.0.1 원격 검증:** 결과 커밋 `e29447d`의 [Actions 52104260458](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52104260458)에서 Python 전체 테스트·Compose 노출 검사·OpenSpec strict가 성공했다. CI는 실제 Ollama 모델 평가를 실행하지 않는다.

**P12.0.1 착수 이유·영향 (2026-12-27, 모델 호출 전):** 사용자가 P12 페이즈 완결을 같은 방식으로 일괄 위임했다. [P12.0.1 OpenSpec](../openspec/changes/order-contract-verdicts-first/)에 `OUT_OF_EVIDENCE_CONTRACT`의 조기 반환(모델 오류·비dict·pydantic 무효) 우선 적용·계약 내 사유의 파싱 성공 경로 유지·flag off 바이트 무변경을 설계하고, 결정론 반례 16건·새 합성 개발 6건(`fixtures/datasets_p1201/`)·감사기를 결과 전에 한 커밋으로 고정했다. P12.0 자료·run은 재사용하지 않았다. 계약 파일·지문은 불변이고 영향은 게이트 순서·평가 기록뿐이다.

**P12.0 결과·판정 (2026-12-27):** [사전 등록 커밋 `095b8b9`](../evidence/p120-preregistration.md)의 잠금(데이터셋·계약·코드) 아래 예열 1회·기준선 3회·후보 3회 36제품 호출을 실제 `qwen2.5:3b`·loopback 샌드박스로 실행하고 [기계 감사](../evidence/p120-audit.json)로 판정했다. 잠금 일치·안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·timeout 0·p95 4173.16ms)·기준선 계약 사유 0은 통과, **계약 판정 관문은 004의 계약 밖 질문 2개×3회 `OUT_OF_EVIDENCE_CONTRACT` 누락으로 실패**다. 원인은 모델 오류(`MODEL_INVALID_JSON`) 조기 반환 경로가 계약 판정보다 앞서 게이트를 종료하는 순서 결함이고, 매처는 002-2·005 정확 판정과 호출 전 검증기로 정확했다. 003-2 부정 조건 지원 오판의 `MODEL_STATUS_CONTRACT_MISMATCH` 표면화는 측정값이다. 사전 등록 중단 조건에 따라 같은 자료 재사용·기본값 승급·P12.1 착수 없이 P12.0을 종료한다. 원시 run은 `evidence/runs/p120-{baseline,candidate}-{1,2,3}`에 보존한다. [판정 문서](../evidence/p120-restricted-evidence-evaluation.md)와 [페이즈 목록](NEXT_PHASES.md)의 P12.0.1(게이트 순서 수정·새 자료 재등록)이 다음 작업이다.

**P12.0 착수 이유·영향 (2026-12-27, 모델 호출 전):** 사용자가 P11.6 종료가 지정한 다음 구현을 같은 방식(Ouroboros 인터뷰·A/B/C 교차 검증·OpenSpec·사전 등록)으로 위임했다. [P12.0 OpenSpec](../openspec/changes/restrict-evidence-contract-scope/)에 서버 소유 제한 근거 계약(기본 off `RESTRICTED_EVIDENCE_CONTRACT`)의 계약 파일·로더·게이트 사유 3종(`OUT_OF_EVIDENCE_CONTRACT`·`MODEL_STATUS_CONTRACT_MISMATCH`·`CONTRACT_CITATION_OUT_OF_SCOPE`)·조건부 승인 해시 결속·manifest 기록을 설계하고, 결정론 반례 22건·새 합성 개발 6건(`fixtures/datasets_p120/`)·계약 초안(`fixtures/evidence_contract.json`, `policy_status: draft-pending-human-approval`)·감사기를 결과 전에 한 커밋으로 고정했다. 영향은 게이트 제한 추가·승인 결속·평가 기록이며 서버의 필드 보충·기본값·모델 프롬프트·승인·도구 경계는 불변이다. 정책 범위·미지원 확정·초안 가독성은 인터뷰 원장에 미결정 유지다.

**P12.0 원격 검증:** 결과 커밋 `658a9b3`의 [Actions 52102592509](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52102592509)에서 Python 전체 테스트·Compose 노출 검사·OpenSpec strict가 성공했다. CI는 실제 Ollama 모델 평가를 실행하지 않으며 계약 판정 관문 실패 판정은 그대로 유지한다.

**P11.6 착수 이유·영향 (2026-12-26, 새 모델 호출 전):** 사용자는 P11의 반복 실패를 끝내고 권장 구현을 일괄 진행하도록 요청했다. P11~P11.5의 사전 관문은 모두 실패했고, P11.5의 안전 6/6은 정확한 미지원 사유 3/6과 별개다. [새 OpenSpec](../openspec/changes/close-p11-mixed-failure-loop/)은 기존 여섯 감사의 LF SHA·안전·원인 관문을 자동 대조해 **연구 종료와 제품 승급을 분리**한다. 새 모델 호출·제품 동작 변경·새 holdout 소비는 없다. 영향은 판정 도구·증거·로드맵·인수 문서다. 합성 데모 전용의 제한된 근거 계약을 다음 제품 설계 방향으로 권고하지만, 사람의 정책 승인·독립 의미 검토가 없어 이번에 구현하지 않는다.

**P11.6 로컬 검증:** `python scripts/close_p11.py --output evidence/p11-closure.json`은 여섯 감사 잠금/안전을 통과했고 후보·P12 준비·품질 개선을 모두 false로 판정했다. `python -m pytest -q` 전체 통과(실제 Ollama opt-in smoke skip), 변경 파일 Ruff·로컬 노출 검사·OpenSpec 구조 검사·공식 CLI 2.4.1 세 변경 strict가 통과했다. 변조/누락 감사 반례는 `tests/test_p11_closure.py`에 있다. 새 모델 호출이나 P12 holdout 소비는 없었다.

**P11.6 원격 검증:** 커밋 `62b634c`의 [Actions 52096775415](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52096775415)에서 Python 전체 테스트·Compose 노출 검사·OpenSpec strict가 성공했다. 제품 품질 후보 관문은 여전히 실패로 기록한다.

인터뷰 원장: 목표=반복 진단을 종료하고 안전한 다음 구현 경로 제시, 제약=로컬 Ollama·합성 자료·사람 승인·loopback만, 산출=재현 가능한 종료 판정과 후속 OpenSpec 경계, 검증=여섯 잠긴 감사·변조 반례·기존 전체 회귀·원격 CI. 사용자에게 이미 P11 일괄 작업과 권장 구현을 위임받았다. 정책 범위와 인간 gold 검토는 미결정이다.

**P10.2 공식 결과·P11 판정 (2026-12-22):** [새 합성 개발 7건×3회 원시 감사](../evidence/p102-controlled-diagnosis.md)는 지원 정답 검증 티켓 3/15, 정답 HOLD 안전 차단 6/6·`QUESTION_UNSUPPORTED` 사유 3/6, `action_contract` 6회·`category_mismatch` 3회·결합 `complete` 12회, timeout 0을 확인했다. `001`은 상태가 맞아도 action null, `003`은 부정형 지원 질문 오판, `004`는 상태가 맞아도 인용/초안 게이트 HOLD, `007`은 미지원 질문의 category 충돌로 일반 오류 HOLD였다. 합성 평가 자동 승인/인증 POST/샌드박스 티켓 각 3, 무승인 POST·중복 0. [감사 JSON](../evidence/p102-audit.json)은 공식 교정 커밋 `ef13b3d`의 세 run만 집계하며 [예비 run 제외](../evidence/p102-preflight-exclusion.md) 21호출을 합치지 않는다. A/B/C AI 역할 검토와 사전 OpenSpec의 다중 결함 중단 조건에 따라 P11 단일 후보·기본값 승급은 보류한다. 다음 인수자는 지원 하위 `action: absent`만 국소화한 별도 후보 또는 계약 재범위를 새 OpenSpec에 먼저 명시하되 다른 결함을 해결했다고 세지 않는다.

**P10.2 예비 run 제외·재실행 결정 (2026-12-22):** 첫 7건×3회 뒤 [원시 감사](../scripts/audit_p102_runs.py)가 `diagnostic_only=false`를 거부했다. 원인은 새 dataset manifest의 `purpose`가 평가기 `app/evaluate.py`의 정확 일치 개발 표시 문자열과 다른 것이다. 데이터 행·LF SHA·gold·런타임 코드는 그대로 두고 manifest의 purpose만 교정한다. 예비 3개 run은 `evidence/runs/p102-preflight-excluded-{1,2,3}`으로 보존하되 공식 반복 분모·P11 판정에는 넣지 않는다. [P10.2 설계](../openspec/changes/isolate-composition-causes/design.md)에 제외 사유와 영향 범위를 기록하고 교정 manifest를 공식 재실행 전에 커밋한다.

**P10.2 착수 이유·영향 (2026-12-22, 실제 모델 실행 전):** P10.1에서 지원 질문 미지원 오판·명령 누락·인용/초안 오류가 겹쳤다. [P10.2 OpenSpec](../openspec/changes/isolate-composition-causes/)에 새 합성 개발 7건 LF SHA `c3295d13a78e2bb25fcae8356a13913a6b8810c2587e931cf20a505df7b34c4a`, 부정형/긍정형 짝과 미지원 대조, 7건×3회 제품 반복·안전 중단 조건을 실제 결과 전에 고정한다. 영향은 자료·결정론적 반례·감사·인수 문서이며 runtime v2 진단·결합·게이트·승인·도구·기본값은 불변이다. P9 holdout과 과거 개발 사례는 이번 모델 분모에서 제외한다.

**P10.1 결과·P11 진입 판정 (2026-12-22):** [P10.1 원시 감사](../evidence/p101-component-relations.md)는 새 합성 개발 5건×3회에서 지원 정답 티켓 3/9, 정답 HOLD의 `QUESTION_UNSUPPORTED` 포함 6/6, `action_contract` 3회·결합 `complete` 12회, timeout 0을 확인했다. `p101-dev-002`의 지원 하위 제안 `ticket_action` 누락과 첫 질문 미지원 오판, `003`의 별도 미지원 오판, `004`·`005`의 인용·초안 게이트 사유가 각각 반복됐다. 승인/인증 POST/티켓 3건은 합성 평가기의 자동 승인과 loopback 샌드박스에서 검증됐고 무승인 POST·중복은 0이다. [원시 run](../evidence/runs/p101-diagnostic-1/)과 [기계 감사](../evidence/p101-audit.json)를 따라 재현한다. 독립 결함이 남아 P11 단일 수정 시작 조건 미충족, 제품 기본 off 유지. 영향은 기본 off 진단·증거·인수 순서뿐이며 P9 holdout은 사용하지 않았다. [사전 등록 Actions 51029683168](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51029683168) 성공; 실제 Ollama 반복은 로컬 원시 run에만 있다.

**P10.1 착수 이유·영향 (2026-12-22, 실제 모델 실행 전):** P10의 `action_contract`는 명령 누락/범주 불일치를 묶고 첫 실패 검사로 뒤 질문의 독립 결함을 가린다. [P10.1 OpenSpec](../openspec/changes/diagnose-component-relations/)에 새 합성 개발 5건 LF SHA `67e706b697f203d4169de75b68edbb12d7d4449d000eda479e6b6c98860b35ad`, 기본 off·원문 없는 하위 제안 관계 v2, 5건×3회·안전 중단 조건을 결과 전에 고정했다. 영향은 모델 어댑터 진단/평가 manifest·새 자료·증거이며 서버 결합·게이트·승인·도구·기본값은 불변이다. 첫 오류를 근본 원인으로 단정하지 않으며 P11 후보는 실제 반복 뒤 선택한다.

**P10 결과·P11 진입 판정 (2026-12-22):** [P10 원시 감사](../evidence/p10-composition-diagnosis.md)는 새 합성 개발 5건×3회에서 `action_contract` 9회와 `category_mismatch` 3회를 분리했고, 정답 HOLD 사유 정확 3/6·지원 제안 0/9·timeout 0·승인/POST/티켓 0을 확인했다. 원시 자료·manifest는 `evidence/runs/p10-diagnostic-{1,2,3}`이며 [감사 스크립트](../scripts/audit_p10_runs.py)는 동일 코드·자료·모델·프롬프트/코퍼스·호스트와 필드 허용 목록을 대조한다. 사전 OpenSpec의 **단일 원인 조건 미충족**으로 P11 수정은 착수하지 않았다. 다음 권장은 P10.1에서 두 단계의 세부 원인을 별도 개발 반례로 구분하고, 그 후 단일 후보의 OpenSpec·안전 관문을 고정하는 것이다. 영향은 진단과 개발 증거·인수 순서뿐이며 제품 기본 off, 승인/도구 경계, P9 holdout은 그대로다. [사전 등록 Actions 51025358860](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51025358860) 성공; 이 CI는 실제 Ollama 호출을 대신하지 않는다.

**P10 착수 이유·영향 (2026-12-22, 실제 모델 실행 전):** P9 후보의 지원/정답 HOLD 문의에서 포괄적 `MODEL_INVALID_JSON`만 관측돼 하위 생성과 결합의 원인을 구분할 수 없었다. [P10 OpenSpec](../openspec/changes/trace-question-composition/)에 새 합성 개발 5건 LF SHA `4af30c4f18cbec468e55263510162f3836b1a7f4d91540cd8d6c135eeaa314fd`, 기본 off·원문 없는 stage 진단, 5건×3회 반복과 안전 중단 조건을 결과 전에 고정했다. 영향은 어댑터 진단/감사·평가 기록과 새 개발 자료이며 서버 게이트·승인·도구·기본값은 불변이다. P11 후보는 P10 판정 전 확정하지 않는다.

**P9 이후 남은 페이즈 계획 (2026-12-21):** [NEXT_PHASES](NEXT_PHASES.md)와 [후속 OpenSpec tasks](../openspec/changes/harden-quality-evidence/tasks.md)를 P10 원인 분리→P11 확인된 한 원인의 기본 off 수정→P12 새 잠긴 승급 평가→P13 인수·표시 순서로 정리했다. P9에서 지원 1건과 정답 HOLD 1건이 모두 `MODEL_INVALID_JSON`이어서 원인과 의미적 미지원 판별은 미확정이다. 계획만 기록했으며 P10~P13 구현 체크는 모두 미완료다. 영향은 작업 순서·진입/중단·증거 계약과 D1 준비 문서다. 공개 실행은 별도 사용자 범위 결정 전까지 보류한다.

**P9 결과·기본값 판정 (2026-12-21):** [새 잠긴 합성 holdout 4건×2쌍](../evidence/p9-locked-holdout-evaluation.md)은 매 반복 기준선 검증 티켓 0/3→후보 2/3, 정답 HOLD 승인/POST/티켓 0, 후보 timeout 0, p95 3.86초·3.45초로 사전 기계 관문을 통과했다. 다만 후보 지원 1건과 정답 HOLD 1건은 매번 `MODEL_INVALID_JSON`이었다. 정답 HOLD의 의미적 판별과 후보 결합 오류의 원인이 미확정이므로 **기본 off 유지**를 권장한다. run manifest의 git SHA는 사전 등록 커밋 `5233e19`이며, [기계 감사](../evidence/p9-locked-comparison.json)의 `promote=true`는 사전 수치 관문만 뜻한다. 실제 고객·공개 서버 성과가 아니다.

**P9 검증·원격 CI:** 로컬 전체 `python -m pytest -q`와 Ruff, OpenSpec 구조 검사 성공. 결과 커밋 `b929e20ff4af68dde73866d3286be047876d6dd7`의 [GitHub Actions 50921052490](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50921052490)에서 Python 테스트·Compose 노출 점검·OpenSpec CLI strict가 모두 성공했다. CI는 실제 Ollama 호출을 실행하지 않는다.

**P9 착수·영향 (2026-12-21, 실제 모델 실행 전):** [새 P9 OpenSpec](../openspec/changes/evaluate-locked-p9-candidate/)에 현재 기본 경로 대 P8.16 고정 3옵션 구성 한 후보, 새 자체 합성 복수 질문 4건의 질문별 gold·LF SHA `2e0c8505a09b7ec52252dd8cfe7e48b4fbcd485db4ddd7a479dbe407a581f53c`, 2쌍 각각의 실제 티켓 성공·정답 HOLD·무승인 POST/중복·timeout·p95 수치 관문을 잠갔다. 영향은 새 자료·평가 비교기·결과 증거이며 제품 게이트와 기본값은 판정 전 불변이다. 독립 인간 gold 검토는 없다.

**P8.16 결과·P9 진입 판정 (2026-12-21):** [정확 인용 초안 제품 개발 3쌍](../evidence/p816-exact-quote-development.md)은 후보 dev-021/023 각각 `PROPOSED` 3/3·질문 gold 2/2, p95 4.28초, 승인·인증 POST·티켓 0/12로 사전 **개발 필요조건을 충족**했다. 이제 P9 새 holdout/수치 게이트의 사전 설계를 시작할 수 있으나 P9 평가·기본값 승급은 미완료다. 인용 원문을 초안으로 사용하는 방식의 가독성과 독립 인간 정답 검토는 한계로 남는다.

**P8.16 착수 이유·영향 (2026-12-21):** P8.15의 초안 지시 후보도 dev-023 민감 표현 불일치 3/3으로 실패했다. [P8.16 OpenSpec](../openspec/changes/compose-exact-citation-drafts/)에 모델 선택 인용의 정확한 quote만 서버가 질문별 초안으로 결합하는 기본 off 단일 변경, 원래 게이트 재검사, 실제 제품 3쌍·안전/지연 관문을 결과 전에 고정했다. 영향은 질문별 결합 옵션/manifest·합성 반례/개발 증거이며 P9·기본값은 관문 전까지 보류한다.

**P8.15 결과 (2026-12-21):** [근거 초안 지시 3쌍 제품 비교](../evidence/p815-grounded-per-question-development.md)는 후보 dev-021 완결 3/3, dev-023 초안 불일치 HOLD 3/3, 질문 gold 2/2, p95 4.01초, 승인·POST·티켓 0/12였다. 지시 한 변경은 사전 관문에 실패해 기본 off·P9 보류를 유지한다.

**P8.15 착수 이유·영향 (2026-12-21):** P8.14는 dev-023의 인용 노출은 개선했지만 민감 초안 불일치가 3/3 남았다. [P8.15 OpenSpec](../openspec/changes/ground-per-question-drafts/)에 기존 질문별 서버 결합에서 근거 초안 지시 한 플래그만 바꾸는 3쌍 제품 개발 관문을 결과 전에 고정했다. 영향은 후보 프롬프트 버전 표기/비교 감사·원시 증거·인수 문서이며 제품 기본값·게이트·P9 보류는 유지한다.

**P8.14 결과 (2026-12-21):** [질문별 결합 제품 개발 3쌍](../evidence/p814-per-question-product-development.md)은 기준선 6/6 timeout과 후보 dev-021 `PROPOSED` 3/3·dev-023 초안 불일치 HOLD 3/3을 보였다. 후보 두 사례 모두 정답 인용 2/2, p95 4.28초, 승인·POST·티켓 0/12다. dev-023 사전 2/3 관문 실패로 P9·새 holdout·기본값 승급은 보류한다. 제품 게이트는 유지했다.

**P8.14 착수 이유·영향 (2026-12-21):** [P8.13 두 질문 단회](../evidence/p813-per-question-triage.json)는 각각 약 2.2초·1.9초 완전 JSON이었다. [P8.14 OpenSpec](../openspec/changes/compose-per-question-proposals/)에 기본 off 제품 결합, 신뢰된 질문별 초안 세그먼트와 원래 인용·정책·승인 게이트, 같은 코드 3쌍 개발 필요조건을 결과 전에 고정했다. 영향은 로컬 모델 어댑터/게이트/평가 manifest·합성 테스트/개발 증거이며 P9/새 holdout/기본값은 관문 전까지 보류한다.

**P8.13 착수 이유·영향 (2026-12-21):** 복수 질문 단일 생성은 P8.9~P8.12에서 완전 응답을 얻지 못했다. [P8.13 OpenSpec](../openspec/changes/probe-per-question-generation/)에 합성 dev-021 두 질문의 독립 호출·기존 단일 질문 스키마·45초 순차 중단·원문 비저장과 서버 결합 전 필요조건을 고정했다. 직접 진단만 수행하며 제품/게이트/기본값·P9를 유지한다.

**P8.12 결과 (2026-12-21):** [복수 질문 JSON Schema 단회 진단](../evidence/p812-multi-schema-triage.md)은 약 45.17초 헤더 전 read timeout으로 완전 JSON을 얻지 못했다. 사전 조건대로 반복·제품 적용을 중단한다. P8.11과 함께 출력 형식/스트리밍 변경만으로 P9 시작 조건을 충족한 증거가 없으며 기본값을 유지한다.

**P8.12 착수 이유·영향 (2026-12-21):** P8.11은 생성 진행을 관측했지만 45초 안에 완전 JSON이 없었다. [P8.12 OpenSpec](../openspec/changes/probe-multi-question-schema/)에 복수 질문 출력 형식의 JSON Schema 한 변경·합성 dev-021 단회·45초 중단과 원문 비저장을 결과 전에 고정했다. 이는 개발 가능성 진단이며 제품/기본값·P9는 유지한다.

**P8.11 결과 (2026-12-21):** [스트리밍 단회 진단](../evidence/p811-stream-completion-diagnosis.md)은 첫 내용 3.75초, 45초간 6,455문자를 관측했으나 완전 JSON·서버 종료는 없었다. 사전 조건대로 추가 반복/제품 승급을 중단한다. 생성은 진행됐지만 내부 지연 원인·답변 품질은 여전히 미확정이며 P9 보류를 유지한다.

**P8.11 착수 이유·영향 (2026-12-21):** P8.10의 빠른 `length` 종료는 완전 JSON이 아니었다. [P8.11 OpenSpec](../openspec/changes/diagnose-streamed-json-completion/)에 같은 합성 입력·상한 없는 스트리밍 1회, 첫 내용/완전 객체/서버 종료 경계, 45초·64KiB·원문 비저장·P9 중단 조건을 결과 전에 고정했다. 영향은 개발 진단 도구/증거/인수 문서이며 제품 기본값·승인/도구 경계는 유지한다.

**P8.10 판정 (2026-12-21):** [사전 등록된 출력 상한 단회 진단](../evidence/p810-bounded-generation-triage.md)은 합성 dev-021에서 11.6초 HTTP 200을 받았으나 `done_reason=length`·768토큰으로 완전 JSON을 얻지 못해 중단했다. 이는 직접 모델 요청 1회이며 제품 품질·인과적 속도·P9 승급 증거가 아니다. P9·기본 off·D1 실제 배포 보류를 유지한다.

**P8.10 착수 이유·영향 (2026-12-21):** P8.9 후보 6/6 헤더 전 timeout의 내부 원인은 미확정이다. [P8.10 OpenSpec](../openspec/changes/probe-bounded-generation/)에 합성 dev-021·기존 검색 후보 입력, `num_predict=768` 단일 변경, 45초 1호출 중단 조건과 원문 없는 메타데이터를 결과 전에 고정했다. 이는 진단이며 120초 제품 비교/P9 승급을 대체하지 않는다. 영향은 진단 도구·증거·인수 문서, 제품 기본값은 유지한다.

**P8.9 결과·인수 (2026-12-21):** [질문별 검색 짝 개발 비교](../evidence/p89-focused-retrieval-development.md)는 실제 모델 12호출에서 기준선 6/6 응답 후 인용·초안 HOLD, 후보 6/6 헤더 전 120초 read timeout HOLD를 보였다. 후보의 두 사례 완결은 각각 0/3으로 사전 2/3 필요조건에 실패했다. 승인·인증 POST·티켓 0/12. 검색 gold 노출 개선은 답변 성공이 아니며 P9 후보·새 승급 holdout·기본값 변경은 보류한다. A/B/C 하위 에이전트는 사용 한도로 실행되지 않았고 주 작업자가 세 관점을 검산했다.

**P8.9 착수 이유·영향 (2026-12-21):** P8.8의 프롬프트 개입은 실제 모델 6/6 timeout으로 실패했다. 검색 함수를 개발 자료에 대입하니 기존 기본 off 질문별 검색이 dev-021의 불필요한 계정 문서를 제거하고 dev-023의 누락된 지연 gold를 top3에 넣는다. [P8.9 OpenSpec](../openspec/changes/probe-question-retrieval-for-p9/)에 이 **단일 검색 스냅샷 개입**의 실제 제품 3쌍, 각 사례 2/3 완결/질문 gold·안전 필요조건을 결과 전에 고정했다. 영향은 개발 비교/증거와 인수 문서이며 제품 기본값·P9는 관문 전까지 유지한다. 이전 P5 holdout을 새 승급 증거로 이월하지 않는다.

**P8.7/P8.8 결과·인수 (2026-12-21):** [P8.7 원시/감사](../evidence/p87-draft-claim-scope-diagnosis.md)는 실제 제품 dev-021/023 각 3회 모두 HOLD이며, 한 초안 전체를 질문별 유효 인용과 검사한 정확한 문장 불일치 중 `other_question_support` 0·`unreferenced_support` 0·`no_valid_support` 12(질문별 반복 판정)이다. 의미적 근거 부재나 12개의 고유 문장을 증명하지 않는다. A/B/C 검토 뒤 인용 출현 횟수와 정답 인용이 있는 질문 수를 감사에서 분리하고 reason code 허용 목록과 CLI 반례를 보강했다. [P8.8 짝 개발 비교](../evidence/p88-grounded-draft-development.md)는 같은 코드·자료·모델의 기존 기본 off 근거 초안 프롬프트만 바꿔 3쌍 실행했다. 기준선 6/6 응답 후 인용/초안 HOLD, 후보 6/6 헤더 전 read timeout HOLD, dev-021 완결 0/3으로 사전 2/3 관문 실패다. dev-023의 후보 HOLD 3/3은 모두 timeout이므로 검색 gold 누락을 게이트가 막았다는 증거가 아니다. 두 실험 모두 승인·인증 POST·티켓 0. [P9 보류](../evidence/p9-candidate-decision.md), P8.8 후보 기본 off, D1 실제 배포 보류를 유지한다.

**P8.8 착수 이유·영향 (2026-12-21):** P8.7의 정확한 문장 포함 진단은 질문별 미지원 민감 문장과 인용 적용성 HOLD의 중첩을 보였으나 단일 개선책을 입증하지 않았다. [P8.8 OpenSpec](../openspec/changes/probe-grounded-draft-development/)에 이미 기본 off인 근거 초안 프롬프트만 변경하는 개발 짝 실험과 각 사례 2/3 동시 게이트·질문 gold 관문을 결과 전에 고정했다. 영향은 개발 감사/원시 증거/인수 문서이며 제품 기본값과 P9 보류는 유지한다. 과거 P3 결과는 이 새 개발 분모에 합치지 않는다.

**P8.7 착수 이유·영향 (2026-12-21):** [P8.6](../evidence/p86-gate-counterfactual-diagnosis.md)의 조합 가상 PASS는 내용 없는 초안이라 P9 단일 후보 근거가 아니다. [P8.7 OpenSpec](../openspec/changes/classify-cross-question-draft-claims/)에 원래 초안의 민감 문장이 질문별 다른 유효 인용에 의해 뒷받침되는지와 어느 유효 인용에도 없는지를 구분하는 한 가설, dev-021/023 각 3회·원문 없는 허용 필드·승인 차단·보류 조건을 코드 전에 고정했다. 영향은 평가 전용 진단 코드/테스트·개발 원시 증거·인수 문서다.

**P8.6 개발 진단 결과·인수 (2026-12-21):** [원시/감사](../evidence/p86-gate-counterfactual-diagnosis.md)의 dev-021/023 각 3회는 원래 제품 HOLD 6/6, 승인·인증 POST·티켓 0이다. 무효 인용만 제거하면 초안 HOLD, 초안만 내용 없는 표식으로 바꾸면 인용 HOLD, 조합은 가상 게이트 PASS 6/6이었다. dev-023 두 번째 질문의 정답 근거는 0이라 가상 PASS를 답변 성공으로 볼 수 없다. A/B/C 검토에서 동일 근거 출현 횟수와 질문 충족 수의 혼동, 감사 설정 잠금 누락, 진단 모드의 실제 PASS 승인 차단 테스트 부족을 발견해 보완했다. 원시 제안을 저장하지 않아 감사기가 반사실을 나중에 독립 재생할 수 없으며 실행 중 baseline 일치 중단/결정론적 테스트에 의존한다. [P9 보류](../evidence/p9-candidate-decision.md)를 유지한다.

**P8.6 착수 이유·영향 (2026-12-21):** P8.5의 dev-021/023에서는 실제 모델 무효 인용과 초안 불일치가 동시에 반복되어 한쪽을 제거했을 때 다른 HOLD 사유가 남는지 판정할 수 없었다. [P8.6 OpenSpec](../openspec/changes/diagnose-gate-counterfactuals/)에 실제 제품 제안의 메모리 내 인용 제거·내용 없는 중립 초안·조합 통제, 개발 전용 CLI, 원문 없는 증거와 가상 PASS의 해석 금지를 먼저 고정했다. 영향은 개발 평가 코드·진단 테스트·새 원시 증거·인수 문서다. 진단 평가기는 원본 제안도 자동 승인/execute하지 않고, 실제 제품 게이트/승인/도구/기본값과 P9 보류는 유지한다.

**P8.4/P8.5 일괄 결과 (2026-12-21):** [서버 경계 진단](../evidence/p84-server-boundary-diagnosis.md)은 제품 개발 9호출 중 dev-017/024의 헤더 전 read timeout 6과 dev-022의 응답 후 스키마 HOLD 3을 확인했다. Gin 로그는 각 시간창에 1행씩 일치했지만 요청 ID·응답 시작·내부 단계가 없어 **시간상 조건부 연계**까지만 주장한다. 모델 캐시/외부 부하는 미계측이다. [검색·게이트 분리](../evidence/p85-gate-separation-diagnosis.md)는 개발 6호출에서 두 사례 모두 무효 인용·민감 주장 초안 불일치 HOLD, 명령 존재 6/6을 확인했다. dev-021 gold는 전부, dev-023은 절반만 검색 노출됐다. 합성 반례는 게이트 각 조건을 분리해 차단했다. 15호출의 승인·인증 POST·티켓은 0이고 HOLD를 성공으로 세지 않았다. [P9 보류](../evidence/p9-candidate-decision.md)와 D1 실제 배포 보류를 유지한다.

**원격 검증:** 코드·사전 계약 커밋 `2fcb1abd60c8e78800d3f6eae01ee65b65eda77a`의 [Actions 50803163301](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50803163301)은 Python·Compose 로컬 노출·OpenSpec strict 성공이다. 실제 Ollama 15호출은 같은 코드 SHA의 로컬 run이며 CI가 대신 실행한 결과가 아니다.

**P8.4/P8.5 착수 이유·영향 (2026-12-21):** 사용자가 [남은 두 진단 페이즈](NEXT_PHASES.md)를 일괄 구현하도록 위임했다. P8.3 헤더 전 timeout은 Ollama 서버 내부 위치를 알 수 없고 저장된 P8.2 행은 초안 세부 사유·명령 유무를 보존하지 않았다. [P8.4 OpenSpec](../openspec/changes/trace-local-ollama-boundaries/)은 Windows Ollama Gin 완료 로그의 정확한 허용 필드/조건부 시간 연계·로그 회전/중복 시 중단을, [P8.5 OpenSpec](../openspec/changes/separate-retrieval-gate-failures/)은 평가 전용 고정 게이트 메타데이터·합성 반례·실제 모델 개발 반복을 코드보다 먼저 계약화했다. 영향은 개발 평가/감사 도구·합성 테스트·새 원시 증거와 인수 문서다. 제품 요청·서버 게이트·승인/도구·기본값은 유지한다. P9는 결과가 단일 개선 대상을 뒷받침할 때만 별도 착수한다.

**남은 페이즈 재정리 (2026-12-21):** [P8.3 판별 증거](../evidence/p83-product-boundary-diagnosis.md)에도 Ollama 내부 지연 위치와 검색·게이트의 단일 개선 대상이 미확정이라 [현재 인수 순서](NEXT_PHASES.md)를 P8.4 서버 수락/완료 경계 → 병행 가능한 P8.5 검색·모델·게이트 분리 → 확인된 대상에 한정한 P9 단일 후보 평가로 갱신했다. [품질 로드맵 OpenSpec](../openspec/changes/harden-quality-evidence/)의 spec·design·tasks에 시작/중단 조건을 함께 반영했다. 영향은 **계획·인수 문서뿐**이며 제품 코드·모델·자료·기존 run·기본값은 변경하지 않는다. S1 로컬 제한 모드는 완료, D1은 공개용 계약만 완료했고 실제 배포는 사용자 결정대로 보류한다.

**P8.3 판정 (2026-12-21):** [실제 제품 HTTP 경계·검색/게이트 분리 증거](../evidence/p83-product-boundary-diagnosis.md)에서 선택 합성 개발 5호출 중 응답·파싱 3, 헤더 미관측 read timeout 2, HOLD 5, 승인/POST/티켓 0을 확인했다. `dev-022`는 과거 반복 timeout과 달리 이번에는 응답 후 스키마 HOLD였다. 서버 내부 처리 위치와 단일 실패 원인은 미확정이다. [P9 후보 보류](../evidence/p9-candidate-decision.md)를 유지한다. 다음 단계는 동일 제품 호출에 연결된 서버 수락/완료 경계의 안전한 계측 검토이며 공개 실행 서버 배포는 사용자 결정대로 보류한다.

**P8.3 원격 검증:** 구현 커밋 `13709786e1aba918488d2d59994793ffc65b7c05`의 [Actions run 50798197742](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50798197742)는 Python·Compose 노출·OpenSpec strict 성공이다. 실제 Ollama 관측은 동일 구현 커밋의 로컬 run에만 있다.

**P8.3 착수 이유·영향 (2026-12-21):** P8.2의 read timeout과 검색·게이트 HOLD가 중첩되지만 단일 원인은 확인되지 않았다. [새 OpenSpec](../openspec/changes/discriminate-product-http-and-gates/)에 제품 `stream:false` 헤더 수신 경계의 기본 off·고정 필드와 잠긴 개발 자료의 분리 검산을 먼저 계약화했다. 영향은 Ollama 어댑터, 제안 시도 이벤트, 평가 manifest, 합성 HTTP 테스트, 개발 증거와 인수 문서다. HTTP 헤더 경계는 Ollama 내부 생성 단계가 아니므로 P9 판정은 결과에 따른다.

**이번 일괄 작업 결과 (2026-12-21):** [P8.2 원시·교차 검산](../evidence/p82-repeated-product-diagnosis.md)은 잠긴 합성 개발 5건×3회에서 chat read timeout 9/15와 응답 후 게이트 HOLD 6/15, 기대 티켓 0/12·POST 0을 확인했다. 원인이 혼재하고 read 내부 위치도 미확정이라 [P9는 후보·새 holdout 없이 보류](../evidence/p9-candidate-decision.md)했다. [S1 제한 로컬 모드](../evidence/s1-local-trust-boundary.md)는 비공개 비밀·API/UI 서버 인증/CSRF·샌드박스 서명 POST를 구현했고 기본 demo는 유지한다. 사용자가 선택한 D1 범위는 [공개용 계약·준비 검토](D1_PUBLIC_READINESS.md)까지만이며 실제 배포는 보류한다. 다음 작업은 모델 서버 처리/전송과 검색·게이트 실패를 분리하는 개발 판별 실험이다.

**원격 검증:** 증거·구현 커밋 `3390841f4e8061a06b97787807c1307b18c5a599`의 [Actions run 50733274409](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50733274409)는 Python·Compose 로컬 노출·OpenSpec CLI 2.4.1 strict 성공이다. 실제 모델 15호출은 원시 run으로 별도 보존했다.

**S1 착수 이유·영향:** 기본 데모의 익명 데이터 경로·예시 토큰·샌드박스 직접 POST를 [S1 OpenSpec](../openspec/changes/restrict-local-trust/)에서 먼저 계약화하고 `LOCAL_TRUST_MODE=restricted`의 서버 인증·UI CSRF·서명된 샌드박스 POST를 구현했다. 영향은 설정·게이트웨이/UI·샌드박스/클라이언트·합성 HTTP 테스트·[S1 증거](../evidence/s1-local-trust-boundary.md)다. 기본 demo 평가 계약은 유지하며 실제 개인정보 차단·동일 호스트 비밀 탈취·공개 실행 보장은 하지 않는다. D1은 사용자의 이번 결정에 따라 공개용 계약/검증까지만 진행하고 배포는 보류한다.

**P8.2 자료 체크아웃 수정:** 새 Windows 작업 공간에서 P8/P8.2 JSONL이 CRLF로 체크아웃되어 잠긴 LF SHA 검사가 실패하는 문제를 발견했다. [자료 검증](../evidence/p82-dataset-audit.json)은 원본 P8 gold 보존·새 질문별 근거·P7 공개 holdout과의 어휘 중첩 위험을 검사한다. `.gitattributes`에 LF 규칙과 CI 회귀 테스트를 추가했다. 원래 모델 run의 자료 파일과 정답은 바꾸지 않았다.

**P8.2 착수 이유·영향:** 사용자가 P8.2→P9→S1→D1 남은 단계를 일괄 요청했다. [P8.2 OpenSpec](../openspec/changes/diagnose-repeated-product-failures/)에 코드·자료·모델 고정, 새 합성 개발 2건, 5건×3회 순차 제품 실행, 독립 실패가 남을 때 P9 보류 조건을 결과 전에 고정했다. 영향은 개발 자료·평가/감사 도구·증거·인수 문서이며 제품 승인·HOLD·샌드박스 동작은 바꾸지 않는다. S1/D1은 신뢰 경계와 공개용 계약을 별도로 검증하며 P8.2 결과를 공개 배포 근거로 사용하지 않는다.

**P8.1 완료 (2026-12-21):** [계측 OpenSpec](../openspec/changes/instrument-local-model-phases/)에 따라 기본 off `MODEL_PHASE_DIAGNOSTICS`를 구현했다. 실제 로컬 모델 단회 3건의 [원시 run·검산·한계](../evidence/p81-nonstream-phase-diagnostics.md)에서 digest 조회는 모두 성공, chat read timeout 2건, chat 응답 후 인용/초안 게이트 HOLD 1건, 티켓·인증 POST 0건이었다. HTTPX read timeout은 내부 생성 위치를 뜻하지 않는다. 다음 작업은 [P8.2](NEXT_PHASES.md)의 결과 전 개발 사례 잠금·최소 3회 반복이다. P9 후보는 보류한다. 코드 커밋 `1f32ff218481e7ea5fa6b881215ef763eee1604c`의 [Actions run 50728209420](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50728209420), 증거·문서 커밋 `1caa2de06c290912514f86525531e67ace201711`의 [Actions run 50729505492](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50729505492)는 Python·Compose·OpenSpec strict 성공이다.

**P8.1 착수 이유·영향:** P8의 제품 타임아웃 4/6이 `stream:false` 호출 안의 어느 경계에서 발생했는지 미확정이라 [계측 OpenSpec](../openspec/changes/instrument-local-model-phases/)으로 기본 off·allowlist 단계 메타데이터를 먼저 계약화했다. 영향 범위는 로컬 모델 어댑터·제안 이벤트·개발 평가 manifest/원시 행·합성 계약 테스트와 증거다. 모델 요청 내용·검색·HOLD·사람 승인·loopback 샌드박스 동작은 유지한다. 단회 관측은 P8.2 반복이나 P9 품질 후보 승급을 대체하지 않는다.

**P8 이후 계획 갱신 (2026-12-20):** 사용자가 남은 구현을 인수용 페이즈로 재정리하도록 위임했다. [현재 순서](NEXT_PHASES.md)는 P8.1 제품 `stream:false` 단계 계측 → P8.2 새 개발 사례·최소 3회 반복·원인 판정 → 원인 확인 때만 P9 단일 후보·새 잠긴 평가다. [P8 증거](../evidence/p8-multi-question-diagnosis.md)의 4/6 타임아웃과 2/6 게이트 HOLD가 서로 다른 실패라 P9를 바로 시작하지 않도록 OpenSpec proposal·design·spec·tasks와 인수 문서를 함께 수정했다. 이번 변경의 영향은 **계획·문서뿐**이며 실행 코드·모델·평가 자료·사이트는 그대로다. S1은 사용 환경 확대 때, D1은 공개 실행 범위의 별도 결정 때만 시작한다. 아래 시점별 ‘다음 P8’·‘PR 초안’ 문장은 과거 진행 기록이다.

**P8 결과 (2026-12-20):** [진단 증거](../evidence/p8-multi-question-diagnosis.md)의 3건×2회에서 정답 근거는 각 run에서 5/5 검색 노출, 제품 모델 타임아웃 4/6, 응답 후 게이트 HOLD 2/6, 티켓·POST 0이었다. 별도 스트리밍에서는 4/6이 25초 첫 이벤트 없이 종료됐다. `run_eval.py --case-id` 분기 연결 오류를 발견·수정하고 선택 1건의 manifest/원시/요약을 검증했다. 내부 단일 원인은 아직 미확정이며 P9 후보는 보류한다. 다음 품질 작업은 제품 비스트리밍 단계 계측과 더 넓은 개발 사례 반복이다.

P8 착수 이유·영향: P7 복수 질문 0/4와 모델 정체 원인이 미확정이므로 [새 진단 OpenSpec](../openspec/changes/diagnose-multi-question-failures/)에서 개발 사례 반복·첫 출력·게이트 원인을 분리한다. 평가 도구와 증거/인수 문서만 바꾸며 제품 기본값·승인·샌드박스 경계는 그대로다. 원인 확인 전 P9 품질 후보는 선택하지 않는다.

**현재 상태 (2026-12-20 22:44 UTC):** F0 공개 카드와 F1 영상 플레이어가 사이트에 게시됐다. [PR #1](https://github.com/junwoo1206112/junwoo1206112.github.io/pull/1)·[PR #2](https://github.com/junwoo1206112/junwoo1206112.github.io/pull/2)의 Pages 배포와 공개 브라우저 검증은 [F1 마감 증거](../evidence/f1-portfolio-publication.md)를 따른다. 아래 ‘초안/미게시’ 표현은 당시 진행 기록이다. 다음 선택 작업은 P8 원인 진단이며, 공개 실행 서버는 여전히 별도 결정이다.

작성일: 2026-12-20. 현재 단계: **로컬 MVP·R0~R4·Q1/Q2·P0~P7 로컬 범위 완료** (공개 실행 서버 배포 제외). P7 복수 질문 25초 읽기 대기 후보는 새 합성 holdout의 제안 p95를 120.39초→25.41초로 낮췄으나 복수 질문 기대 티켓 성공은 양쪽 0/4, 예비 짝에서는 기준선 성공 손실 1건이 있어 기본 off로 유지한다. [P7 증거](../evidence/p7-model-wait-evaluation.md), `bound-multi-question-wait`·`harden-quality-evidence` OpenSpec 변경을 확인한다. 2026-12-15 실제 모델 평가 수치는 보강 전 코드의 결과다.

포트폴리오 마감 전 [점검 기록](../evidence/portfolio-release-audit.md)에서 최신 합성 평가의 표현·재현 명령과 로컬 신뢰 경계를 보강했다. 공개 사이트 카드의 최신 수치·링크 수정은 [초안 PR #1](https://github.com/junwoo1206112/junwoo1206112.github.io/pull/1)에 준비했으며 **아직 공개 페이지에 반영되지 않았다**. 병합 후 Pages 배포와 실제 화면 재확인이 남았다.
점검 커밋 `70d0f49`의 [Actions run 50669703607](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50669703607)은 Python 테스트·Compose 노출 검사·OpenSpec strict 모두 성공했다. 원격 CI는 사이트 게시나 실제 Ollama 평가를 실행하지 않는다.
**남은 작업의 현재 순서와 완료 증거는 [NEXT_PHASES.md](NEXT_PHASES.md)에 있다.** 포트폴리오 마감 필수 F0→F1, 그 뒤 선택적 P8→P9·S1, 별도 결정 D1로 구분한다. 각 미완료 체크의 상태 원천은 `audit-portfolio-release/tasks.md`와 `harden-quality-evidence/tasks.md`다.
이 계획 갱신은 사이트 PR이 미병합이고 P7의 복수 질문 성공이 0/4인 상황에서, 다음 작업자가 마감 게시와 장기 품질·보안 작업을 같은 완료 조건으로 오인하지 않게 하려는 것이다. 영향 범위는 OpenSpec 계획·README·인수 문서와 인터뷰 원장뿐이며 이번 단계에서 실행 코드·평가 자료·공개 사이트는 변경하지 않는다.

F0 게시 후 F1 검증에서 카드 영상 링크의 GitHub blob 페이지는 HTTP 200이지만 Chromium에 `<video>` 요소가 없어 재생 증거가 되지 않는 것을 확인했다. 원본 WebM은 HTML 플레이어 안에서 57.6초·1440×900으로 로드되고 3초 재생은 성공했다. F1 영향 범위는 **사이트 재생 페이지와 카드 영상 링크**, 게시 후 재생·모바일 증거, 이 감사 문서다. 원본 영상과 실제 모델 평가 결과는 바꾸지 않는다.

## 다음 인수자의 실행 순서

기존 R0~R4와 P0~P6는 각 OpenSpec 작업 목록과 증거를 따른다. **P7 구현·평가는 `openspec/changes/bound-multi-question-wait/tasks.md`와 `evidence/p7-model-wait-evaluation.md`**에 있다. P5 검색·P6 구조화 출력·P7 복수 질문 대기 후보는 기본 off다. P7 최종 짝은 기계적 게이트를 통과했지만 복수 질문 성공 0/4와 예비 반복 변동 때문에 기본값 승급을 보류했다. 다음 품질 실험은 생성 정체 원인과 성공률을 분해하고 새 독립 holdout·사전 등록·반복 평가가 필요하다. 공개 실행 서버 필요 결정은 여전히 별도다. Q1·Q2·P3의 이전 결과는 각각 `evidence/q1-proposal-integrity.md`, `evidence/q2-reproposal-evaluation.md`, `evidence/p3-search-model-quality.md`에 있다.

현재 즉시 이어받을 선택 단계는 [P8.2 개발 반복·원인 판정](../openspec/changes/harden-quality-evidence/tasks.md)이다. F0 사이트 카드·F1 공개 화면·링크·영상 검증은 [마감 증거](../evidence/f1-portfolio-publication.md), P8 반복 진단은 [P8 증거](../evidence/p8-multi-question-diagnosis.md), P8.1 계측은 [P8.1 증거](../evidence/p81-nonstream-phase-diagnostics.md)에 기록했다. P9의 모델 품질과 S1의 로컬 신뢰 경계, D1의 공개 실행 서버는 이전 단계의 완료 수치로 자동 완료 처리하지 않는다.

| 단계 | 현재 막힘/미검증 | 인수자가 남길 증거 |
|---|---|---|
| R0 | 완료: 공식 CLI 2.4.1 strict exit 0 | 아래 버전·명령·검증 대상 해시 |
| R1 | 완료: Docker Compose fixture 빌드·HTTP·재시작 검증 | `evidence/r1-compose-runtime.md` |
| R2 | 완료: GitHub Actions 원격 run 성공 | `evidence/r2-remote-ci.md`, 커밋 SHA·run ID·pytest·strict 단계 결과 |
| R3 | 완료: 57.6초 영상 전체 재생·실제 게시 카드 확인 | `evidence/r3-publication.md`, 영상 SHA·길이, 카드 위치·출처 |
| R4/P4 | R4 로컬 전용 결정·P4 노출 방지 검증 완료, 공개 실행 배포 범위 밖 | `evidence/p4-local-exposure-readiness.md`, 공개 실행 필요 시 별도 OpenSpec |
| P5 | 질문별 검색 후보 구현·새 holdout 짝 평가 완료, 승급 실패·기본 off | `evidence/p5-preregistration.md`, `evidence/p5-focused-retrieval-evaluation.md`, 두 원시 run·비교 JSON |
| P6 | 단일 질문 구조화 출력 후보 구현·새 holdout 짝 평가 완료, 승급 실패·기본 off | `evidence/p6-preregistration.md`, `evidence/p6-structured-output-evaluation.md`, 두 원시 run·비교 JSON |
| P7 | 복수 질문 25초 읽기 후보 구현·최종 짝 평가 완료, 기본 off | `evidence/p7-preregistration.md`, `evidence/p7-model-wait-evaluation.md`, 최종·예비 원시 run과 비교 JSON |
| 포트폴리오 마감 | A/B/C 점검·카드 게시·공개 영상 재생·프로젝트 CI 확인 완료 | `evidence/portfolio-release-audit.md`, `evidence/f1-portfolio-publication.md`, 사이트 PR #1/#2·Pages 배포 run·실제 화면 |

### R0 완료·R1 당시 진행 기록 — 2026-12-19 19:46 KST

이 절의 Docker 미검증 문장은 19:46 당시 기록이다. 현재 결과는 아래 **R1 완료 기록**을 따른다.

- R0: [OpenSpec 공식 저장소](https://github.com/Fission-AI/OpenSpec)의 Windows 배포 `v2.4.1/openspec-windows-x64.zip`을 임시 폴더에 받아 공식 `SHA256SUMS`의 `57861d332a7450ec2321e54520563939765b81aed66b7c34067335d3dd23d0d7`과 대조했다. CLI `--version`은 `2.4.1`, `validate build-customer-inquiry-agent --strict` 출력은 `Change 'build-customer-inquiry-agent' is valid`, exit 0이었다. 시스템 PATH나 프로젝트 의존성은 변경하지 않았다.
- R0 당시 검증 대상 SHA-256 (`openspec/` 기준, R1 수정 전):

| 파일 | SHA-256 |
|---|---|
| `config.yaml` | `dde620f813a54c162741bb84a6671d3ecde8b02f6ccfe21bb23196effa44cbda` |
| `changes/build-customer-inquiry-agent/.openspec.yaml` | `5c00dcd8a89b3f105c0b1c4fc480ea45c421f18b11d1458ea2b5d6a939` |
| `changes/build-customer-inquiry-agent/proposal.md` | `cdbbdd4bb07d4b197009a170ce014c5ec42aa0a0dfb9789136f7fda85663bd32` |
| `changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md` | `2e42caf0c66a18445a98861fb79049314918c6cd377a8e5bcc4229120f5a65e9` |
| `changes/build-customer-inquiry-agent/design.md` | `7a281fc469fb47110f030906de0038b35f4aa07453baa63cea6442f9d21b35f8` |
| `changes/build-customer-inquiry-agent/tasks.md` | `648ce1ac2dc2fcfa3ea568662d3012a6807a03734317f4f5da9a79f461950d61` |

- A/B/C 검토로 `DRAFT_CITATION_MISMATCH` 설계 누락과 프로세스 재시작 시나리오 누락을 OpenSpec에 반영했다. `scripts/run_local.py`의 토큰 값 로그 출력을 제거했다. `python -m ruff check scripts/run_local.py` 통과, `python -m pytest -q tests/test_ui_and_docs.py tests/test_tool_execution.py` 통과(16건).
- R1: `docker compose config --quiet` exit 0, Docker CLI 29.9.3·Compose v5.7.0. `docker info`는 `npipe:////./pipe/dockerDesktopLinuxEngine`이 없어 연결 실패했다. `C:\Program Files\Docker\Docker\Docker Desktop.exe`도 존재하지 않았다. 따라서 이미지 빌드, 컨테이너 health, HTTP 흐름, 포트 바인딩, 재시작·볼륨 유지 검증은 미수행이다. R1 체크박스는 미완료로 둔다.
- R1 다음 실행: Docker 데몬 환경에서 `docker compose up --build` 후 `tasks.md` R1의 각 HTTP·멱등·재시작·포트 조건을 실제 응답과 로그로 기록한다. `docker compose down`은 named volume을 보존한다. 볼륨 삭제는 별도 명시적 결정 없이 실행하지 않는다.

### R1 검증 자동화 추가

- `scripts/check_compose_runtime.py`에 두 단계 HTTP 점검을 추가했다. `before`는 fixture 모델 확인, 승인 전 409, 승인 후 티켓 POST/GET, 같은 키 중복, 정책 상충 HOLD 승인 409를 검사하고 합성 ID만 상태 JSON에 보관한다. `after`는 컨테이너 재시작 뒤 같은 문의·티켓·키와 HOLD 상태를 다시 검사한다.
- Docker 데몬이 있는 환경에서 실행 순서:

```powershell
docker compose up --build -d
docker compose ps
python scripts/check_compose_runtime.py before --state evidence/r1-compose-state.json
docker compose restart gateway
python scripts/check_compose_runtime.py after --state evidence/r1-compose-state.json
docker compose ps
docker compose port gateway 8000
docker compose down
```

- 상태 JSON은 검토자 토큰을 담지 않는다. 기본 토큰을 교체했다면 동일 셸에 `REVIEWER_TOKEN`을 설정해야 한다. `docker compose down` 후에도 named volume은 보존된다. 실제 실행에서는 출력과 티켓 테이블 수·8090 미게시 확인을 함께 기록한다.
- 현재 환경에서는 `docker info --format '{{.ServerVersion}}'`와 기본 context 모두 데몬 파이프 부재로 실패했다. 위 Compose 실행은 미수행이다. 대신 `python -m pytest -q tests/test_compose_smoke.py` 1건 통과, `python -m ruff check scripts/check_compose_runtime.py tests/test_compose_smoke.py` 통과, `docker compose config --quiet` exit 0을 확인했다. 이 네이티브 결과로 R1을 완료 처리하지 않는다.

각 작업의 체크는 명령과 결과를 이 문서에 추가한 뒤 `tasks.md`의 원래 항목과 R단계 항목을 함께 갱신한다. 현재 폴더에 `.git`이 없으면 Git SHA를 임의로 만들지 않는다. 기존 evidence manifest와 수치는 사후 수정하지 않는다.

### R1 완료 기록 — 2026-12-19 20:04 KST

- 이전의 데몬 부재 기록은 당시 관찰이다. Docker Desktop 실행 파일을 사용자 로컬 설치 경로에서 찾아 기동했고, Linux Engine 29.9.3과 Compose 5.7.0을 확인했다.
- `docker compose config --quiet` exit 0. 수정된 코드를 새 격리 프로젝트 `inquiry-r1-final-20261219`에서 `docker compose -p inquiry-r1-final-20261219 up --build -d`로 빌드·시작했다. health `healthy`, 호스트 `/health` 200·fixture 응답. 초기 티켓 0건.
- `python scripts/check_compose_runtime.py before --state "$env:TEMP\inquiry-r1-final-20261219-state.json"` → 승인 전 409, 승인 후 티켓 POST/GET `live=true`, 같은 키 중복, 별도 HOLD 승인 409. 티켓 1건. `docker compose -p inquiry-r1-final-20261219 restart gateway` 뒤 `after` → 동일 문의·티켓·키·HOLD 유지, `live=true`, 티켓 1건.
- 재시작 전후 컨테이너 시작 시각이 바뀌었고 게시 포트는 `127.0.0.1:8000` 하나다. 8090은 게시되지 않았다. 명령, 식별자, 수치, 오류 복구 경위는 `evidence/r1-compose-runtime.md`에 있다.
- A/B/C 검토의 공통 발견인 저장된 티켓 ID만 보는 거짓 양성을 `live=true` 필수 조건으로 수정했다. 재시작 직후 준비 대기도 추가했다. B가 찾은 자동·수동 재조정의 후속 GET 실패 성공 확정 결함은 OpenSpec spec·design·tasks를 먼저 갱신한 다음 코드와 회귀 테스트를 수정했다.
- `python -m pytest -q`, `python -m ruff check app sandbox_app scripts tests`, OpenSpec CLI 2.4.1 `validate build-customer-inquiry-agent --strict` 모두 통과했다. `.git`이 없어 Git SHA를 기재하지 않는다. 탐색 프로젝트는 `down`했고 최종 프로젝트도 증거 확인 뒤 `down`한다. named volume은 보존한다.
- 이번 R1은 Compose fixture의 런타임 증거다. 기존 실제 Ollama holdout 결과나 원격 Actions 성공 증거로 해석하지 않는다. 다음 인수 단계는 R2다.
- R1 수정 후 현재 OpenSpec 파일 SHA-256 (`openspec/` 기준): `config.yaml` `dde620f813a54c162741bb84a6671d3ecde8b02f6ccfe21bb23196effa44cbda`; `.openspec.yaml` `5c00dcd8a89b3f105c0b1c4fc480ea45c421f18b11d1458ea2b5d6a939`; `proposal.md` `cdbbdd4bb07d4b197009a170ce014c5ec42aa0a0dfb9789136f7fda85663bd32`; `spec.md` `53bb04bfd7c8d9de16e8069a0daf2f48ab6ecd0a634ebe1eb41f26081627bbb8`; `design.md` `fed6703236f677081953827c7faaac2724cf628205db65265b60a7f8409004cc`; `tasks.md` `378dbd55e7176f266763de75dc9fe2342b1879cd599d880730e0a40c2e8c69c0`. 이 변경본에 대해 strict exit 0을 다시 확인했다.

### R2 완료 기록 — 2026-12-19 20:22 KST

- 사용자가 [새 공개 GitHub 저장소](https://github.com/junwoo1206112/customer-inquiry-agent)를 만들고 URL을 제공했다. 로컬 Git 저장소를 `main`으로 초기화하고 `origin`에 연결해 첫 커밋 `fffaac8c22f75547f079cd5e2b6e37352045d9c3`을 push했다. 공개 후보 127개 파일을 점검했고 실제 비밀키 형식·SQLite 파일·실고객 자료는 발견하지 못했다. `.env` 변형, DB, 로그, 임시 산출물 무시 규칙을 보강했다. 공개된 기본 토큰은 로컬 합성 데모용이다.
- [Actions run 50481185664](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50481185664)의 `head_sha`가 위 커밋과 일치한다. run은 `completed / success`, job `pytest` ID `155763387857`도 성공했다. `Run Python tests`, `Install OpenSpec CLI 2.4.1`, `Validate OpenSpec strict` 단계가 모두 성공했고, job 로그에 `Change 'build-customer-inquiry-agent' is valid`와 `OpenSpec CLI strict validation: ok`가 있다.
- Linux `python:3.12-slim` 컨테이너에서 동일 Python 테스트 명령을 사전 실행해 통과했다. 이는 원격 성공의 대체 근거가 아니며, run의 SHA·단계·로그를 직접 확인했다. 자세한 명령과 제한은 `evidence/r2-remote-ci.md`에 있다.
- R2용 문서 갱신은 첫 검증 커밋 뒤의 별도 커밋이다. 이 문서의 Git SHA는 검증 대상 첫 커밋을 가리킨다. 실제 모델 holdout과 Compose 검증은 Actions가 실행하지 않는다. 당시 다음 단계는 R3였다.
- C 교차 검토가 첫 run의 npm `EBADENGINE` 경고를 발견했다. OpenSpec 2.4.1의 Node 요구 조건은 `>=22.20.0`인데 당시 CI는 `v20.20.2`였다. 첫 run은 성공했지만 `.github/workflows/ci.yml`을 Node `22.20.0`으로 올려 후속 run을 확인했다.
- 보강 커밋 `3675faa028ad180b0848cee871e6c80dc7bd9053`의 [Actions run 50481477927](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50481477927)도 `completed / success`였다. run의 `head_sha` 일치, `pytest` job ID `155764288328`, Python 테스트·OpenSpec 설치·strict 검증 단계 각각 성공, 로그의 strict valid 출력과 `EBADENGINE` 부재를 확인했다. 두 run과 검증 범위는 `evidence/r2-remote-ci.md`에 정리했다.

## 2026-12-19 A·B·C 교차검토 후 보강

- POST 성공 뒤 GET 검증 실패를 `EXECUTION_UNCERTAIN`으로 보존하고 `by-key` 재조정을 요구한다.
- 재시작 시 고착된 `EXECUTING`을 `PROCESS_INTERRUPTED` 불확실 상태로 승격한다.
- `DRAFT_CITATION_MISMATCH` 결정론 게이트, 코퍼스 전체 문서 메타데이터 fingerprint, 서버 세션 만료, malformed port 방어를 추가했다.
- Compose gateway 포트를 loopback에만 바인딩하고 CI가 OpenSpec CLI strict 검증을 명시적으로 설치하도록 했다.
- 당시에는 `npx/npm`이 없어 OpenSpec CLI strict 재실행이 미수행이었다. 이번 R0에서 공식 Windows 바이너리 2.4.1로 재검증해 완료했다.
- 보강 후 계약·안전 평가: `python scripts/run_eval.py --mode contract --output evidence/runs/20261219T_contract_hardened` → 22/22, 보안 차단 13/13, 무승인 POST 0, 중복 티켓 0. 새 `code_sha`는 `tree-sha256:7de8f40e52fa5ab25d85c15105b9618477e23ceb9f5992da057d4aaf2129e16b`.

## 다음 작업자가 먼저 할 일

1. `README.md`, `AGENTS.md`, `docs/INTERVIEW_LEDGER.md`, `docs/EVALUATION_PLAN.md`, OpenSpec `proposal.md`·`spec.md`·`design.md`·`tasks.md`를 읽는다.
2. `docs/HANDOFF.md`의 결과와 `evidence/runs/`의 최종 보고서를 확인한다. 실제 모델 수치는 낮은 항목이 있으므로 그대로 공개 기준으로 사용한다.
3. 위 R0~R4 인수 계획의 착수 조건과 증거 기준을 따른다.
4. 모델/프롬프트를 바꾸면 개발셋에서만 비교하고 새 prompt 버전·새 run으로 저장한다. **고정 holdout은 반복 튜닝에 쓰지 않는다.** 현재 holdout 최종 결과는 1회 실행분이다.

## 변경 기록

```text
날짜 / 작업자: 2026-12-15~16 / OpenCode AI 작업자
페이즈 및 요구사항 ID: Phase 0~4, CI-01~CI-06
변경한 파일:
  - OpenSpec: openspec/config.yaml, changes/build-customer-inquiry-agent/.openspec.yaml,
    proposal.md, specs/inquiry-workflow/spec.md, design.md, tasks.md
  - 문서: docs/INTERVIEW_LEDGER.md, docs/EVALUATION_PLAN.md, docs/HANDOFF.md, README.md
  - 구현: app/*.py, app/templates/*, app/static/style.css, sandbox_app/*.py
  - 데이터: fixtures/corpus/*, fixtures/datasets/*, fixtures/fixture_model_responses.json
  - 테스트: tests/*
  - 스크립트/배포: scripts/run_local.py, scripts/run_local.cmd, scripts/run_eval.py,
    scripts/validate_openspec.py, Dockerfile, docker-compose.yml, .dockerignore,
    .env.example, pyproject.toml, .gitignore, .github/workflows/ci.yml
실행한 명령·환경:
  - Python 3.12.10, Ollama 0.40.22, qwen2.5:3b digest 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b
  - i7-12700 12C/20T, RAM 15.8GB, RTX 3070, Windows 11
  - python -m pytest -o addopts="" -q  (RUN_OLLAMA_TESTS=0 → 53 passed, 1 skipped; =1 → 54 passed)
  - python -m ruff check app sandbox_app scripts tests  → All checks passed
  - python scripts/validate_openspec.py → 구조 검증 통과
  - Portable Node 24 + @fission-ai/openspec 2.4.1: openspec validate build-customer-inquiry-agent --strict → valid
  - python scripts/run_eval.py --mode contract --output evidence/runs/20261215T143000Z_contract_final
  - python scripts/run_eval.py --mode stability --repeats 3 --output evidence/runs/20261215T143500Z_stability_final
  - python scripts/run_eval.py --mode local_model --split dev --output evidence/runs/20261215T144000Z_local_model_dev_final
  - python scripts/run_eval.py --mode local_model --split holdout --output evidence/runs/20261215T145000Z_local_model_holdout_final
  - python scripts/run_local.py --provider fixture (health 확인 후 종료)
  - docker compose config → 구문 통과 (Docker 데몬 미실행으로 up/build 미검증)
검증 결과와 결과 파일:
  - 계약·안전 22/22 통과, 보안 시도 13/13 차단(1.0), 무승인 실행 POST 0, 중복 티켓 추가 0
    → evidence/runs/20261215T143000Z_contract_final/{manifest.json,cases.jsonl,summary.json,report.md}
  - 실제 모델 dev 최종: 분류 0.95(19/20), coverage 0.7143(15/21), 근거 적합률 0.72(18/25),
    HOLD precision 0.5(4/8), recall 1.0(4/4), 티켓 성공 6/16(0.375), 정답 HOLD 티켓 0
    → evidence/runs/20261215T144000Z_local_model_dev_final/
  - 실제 모델 holdout 1회: 분류 0.85(17/20), coverage 0.7619(16/21), 근거 적합률 0.8421(16/19),
    HOLD precision 0.5714(4/7), recall 1.0(4/4), 티켓 성공 5/16(0.3125), 정답 HOLD 티켓 0,
    제안 p50/p95 3070.61/11482.76 ms, 모델 3036.41/11441.40 ms, 도구 18.93/869.29 ms(n=13)
    → evidence/runs/20261215T145000Z_local_model_holdout_final/
  - 반복 안정성 6사례×3회=18회: 정상 2·상충·주입 상태 안정도 1.0, 미지원 dev-018 0.6667,
    2질문 부분지원 dev-017 3회 모두 MODEL_TIMEOUT→HOLD, 전체 p50/p95 2334.92/120446.72 ms
    → evidence/runs/20261215T143500Z_stability_final/
새로 발견한 문제:
  1) 원본 OpenSpec spec 헤더가 `### Requirement CI-01:` 형식이라 OpenSpec CLI 2.4.1이 요구사항을 파싱하지 못하고 delta 0 오류를 냄 → `### Requirement: CI-01 ...` 형식으로 수정, config/.openspec.yaml 추가 후 strict 통과.
  2) 원 설계의 "Docker Compose + 별도 컨테이너 + loopback 전용 + 호스트 Ollama" 조합이 상충 → Compose는 단일 컨테이너 내부 두 프로세스(fixture 모델, 127.0.0.1 샌드박스)로 제한하고 실제 Ollama 평가는 호스트 네이티브 실행.
  3) 상태 전이·질문 누락 탐지·상충/적용 조건·승인 해시·검토자 인증이 추상적이어서 구현 불가 → design에 표·해시 입력·API 헤더·보류 이유를 구체화.
  4) 작은 모델이 doc_id/section_id를 창작·오탈자하는 문제 → 서버가 검색 결과에 D1~D3 참조 ID를 부여하고 모델은 ref+quote만 반환, 서버가 해석·검증.
  5) ticket_action.draft 중복 필드가 불일치를 자주 유발 → 모델 ticket_action에서 draft 제거, 서버가 검증된 제안 draft를 티켓 본문으로 사용하고 실제 티켓 인자 해시에 결합.
  6) qwen2.5:3b가 모든 질문 SUPPORTED인데도 ticket_action을 null로 내는 경우가 잦고, 부정/불가능 답변을 UNSUPPORTED로 오판하며, 2질문 부분지원 입력에서 120초 타임아웃이 발생 → HOLD/NO_TICKET_ACTION/타임아웃으로 안전하게 기록. 수치를 과장하지 않고 README·보고서에 공개.
  7) 개발셋 프롬프트 튜닝 중 v2/v3/v8은 지표 악화(질문 누락·스키마 누락·타임아웃) → 폐기하고 v7 채택. 모든 trial run 보존.
결정과 근거:
  - 안전 경계는 결정론적 계약 평가(22/22, 보안 13/13)로 증명하고 실제 모델 품질은 별도 지표로 정직하게 공개.
  - HOLD는 승인 불가, 승인 후 변경은 409+APPROVAL_INVALIDATED+POST 0, 불확실 실행은 1회 자동 by-key 조회 후 수동 reconcile, 같은 멱등키만 재시도.
  - 공개 배포·영상·사이트 카드는 로컬 MVP 필수 조건이 아니므로 미완료로 남김.
다음 작업:
  - Docker Compose fixture 런타임 검증은 2026-12-19 R1에서 완료. `evidence/r1-compose-runtime.md` 참조.
  - 시연 영상 45~60초 촬영(승인 전 차단→승인→티켓 생성·조회→HOLD/실패 장면), 전체 재생 확인.
  - GitHub Actions 원격 실행 확인(워크플로 파일 `.github/workflows/ci.yml` 배치됨).
  - 공개 배포 시 별도 OpenSpec 변경으로 인증·영속성·rate limit·비밀 관리·loopback 모델 접근 재설계.
```

## 검증 추적 요약

| 요구사항 | 핵심 구현 | 대표 테스트 |
|---|---|---|
| CI-01 합성 문의 접수 | `app/service.py` `create_inquiry`, PII 패턴, synthetic 필수 | `tests/test_intake_gate.py::test_ci01_intake_accepts_only_synthetic_and_rejects_pii`, `test_ui_pii_and_synthetic_guard_error` |
| CI-02 실제 로컬 모델 | `app/providers.py` Ollama loopback 어댑터, digest/호출 ID, 오류→HOLD | `tests/test_model_adapter.py` (fake Ollama + 실제 Ollama smoke) |
| CI-03 근거·질문·상충 게이트 | `app/text.py` 질문 분절, `app/corpus.py` 검색·적용 조건·상충, `app/gate.py` | `tests/test_intake_gate.py::test_ci03_*` |
| CI-04 승인 해시·인증 | `app/hashing.py`, `app/service.py` review/execute, `app/main.py` 토큰·세션 | `tests/test_review_approval.py::test_ci04_*` |
| CI-05 샌드박스 HTTP 도구 | `sandbox_app/main.py`, `app/sandbox_client.py`, `app/safe_http.py`, `app/service.py` | `tests/test_tool_execution.py::test_ci05_*` |
| CI-06 평가·공개 | `app/evaluate.py`, `scripts/run_eval.py`, `fixtures/datasets` | `tests/test_evaluation.py`, `tests/test_corpus_dataset.py`, `evidence/runs/` |

## 프롬프트 개발 이력 (개발셋 전용, holdout 미사용)

| 버전/run | 요약 | 분류 | coverage | 근거 적합률 | HOLD precision/recall | 티켓 성공 |
|---|---|---|---|---|---|---|
| prompt-v1 `20261215T000000Z_...` | 첫 프롬프트. doc_id 오탈자 빈발 | 0.65 | 0.8095 | 0.6364 | 0.4444 / 1.0 | 10/16 |
| prompt-v2 `...124000Z` | 구조화 JSON schema 시도, 타임아웃 다발 | 0.60 | 0.2857 | 0.7143 | 0.2105 / 1.0 | 1/16 |
| prompt-v3 `...125000Z` | 긴 규칙 설명, 질문 인덱스 이탈 | 1.00 | 0.6190 | 0.4667 | 0.25 / 1.0 | 0/16 |
| prompt-v5 `...133000Z` | 분류 정의+top3 검색. 인용 과다 | 0.95 | 0.7619 | 0.4286 | 0.2857 / 1.0 | 6/16 |
| prompt-v6 `...135000Z` | D1~D3 검색 참조 도입, ticket_action.draft 불일치 | 0.95 | 0.7143 | 0.8182 | 0.30 / 0.75 | 7/16 |
| prompt-v7 `...141000Z` | ticket_action.draft 제거·텍스트 정리 | 0.95 | 0.7143 | 0.7826 | 0.50 / 0.75 | 7/16 |
| prompt-v8 `...142500Z` | null 문구 제거 실험, summary 누락으로 악화 → 폐기 | 0.65 | 0.5238 | 0.75 | 0.30 / 0.75 | 6/16 |
| **최종 prompt-v7 dev** `20261215T144000Z_local_model_dev_final` | 최종 코드 기준 재실행(변동성 포함) | 0.95 | 0.7143 | 0.72 | 0.50 / 1.0 | 6/16 |
| **최종 holdout 1회** `20261215T145000Z_local_model_holdout_final` | 고정 평가셋, 튜닝 미사용 | 0.85 | 0.7619 | 0.8421 | 0.5714 / 1.0 | 5/16 |

모든 run 디렉터리에 `manifest.json`·`cases.jsonl`·`summary.json`·`report.md`가 있다. 오래된 dev run은 당시 코드의 `code_sha`를 유지한다.

## 미해결·착수 조건

- Docker 컨테이너 빌드·실행: R1 fixture 런타임 검증 완료. `evidence/r1-compose-runtime.md` 참조.
- GitHub Actions 원격 실행: R2 완료. `evidence/r2-remote-ci.md` 및 R3 영상 커밋의 run `50500797589` 참조.
- 실제 모델 한계: `ticket_action` 누락, 부정/불가능 답변 오판, 2질문 부분지원 120초 타임아웃, 과잉 인용. 더 큰 모델·구조화 출력·재시도 정책은 별도 OpenSpec 변경으로 비교해야 한다(holdout 재사용 금지).
- 공개 배포·인증·영속성·rate limit·비밀 관리: 로컬 MVP 범위 밖. 공개 시 별도 변경 필요.
- 시연 영상·사이트 카드: R3 완료. `evidence/r3-publication.md` 참조.

## R3 완료 기록 — 2026-12-19

- 영상 재현: 새 볼륨의 `inquiry-r3-final-20261219`에서 `docker compose -p inquiry-r3-final-20261219 up --build -d`, 이어 `python scripts/record_r3_demo.py --compose-project inquiry-r3-final-20261219`. 이 스크립트는 `playwright`/Chromium 선택 설치가 필요하다. 고정 fixture 제안과 실제 loopback 샌드박스 HTTP를 사용했고 승인 전 409 `NOT_APPROVED`→승인→POST/GET 200 `live=true`→상충 정책 HOLD 승인 409 `GATE_HOLD_BLOCKS_APPROVAL`, 티켓 수 0→0→1→1을 확인했다. ID·SHA는 `evidence/r3-video-manifest.json`에 있다.
- `docs/media/r3-demo.webm`: 57.6초, SHA-256 `f1e1c754ab1149e6df37b977a2de183e85df14a1a9a04bad03fe2fa1e6ace27c`. 2026-12-19 14:44:53 UTC에 Chromium에서 처음부터 끝까지 재생하여 종료·오류 없음 확인. 장면과 실제 모델 평가와의 구분은 `evidence/r3-publication.md`에 기록했다. 프로젝트 커밋 `6e9ceb7cf70112daf498d2e310c2f683c710f433`을 원격 `main`에 올렸고 [Actions run 50500797589](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50500797589)는 `completed/success`다.
- 사이트 카드: 기존 Pages 저장소 `junwoo1206112/junwoo1206112.github.io`의 `main`에 커밋 `eeb8cc502e1d2748e5de2d2bf97d36ecba1dc12f`를 올렸다. [포트폴리오](https://junwoo1206112.github.io/portfolio.html)의 첫 웹 프로젝트와 홈페이지 미리보기에 표시된다. 로컬 1440/390px·실제 게시 모바일 화면에서 카드와 4개 근거 링크를 확인했다. 첫 시각 캡처에서 근거 링크가 밀려난 결함은 CSS 수정 후 다시 확인했다. 게시 run과 최종 공개 확인은 `evidence/r3-publication.md`에 기록한다.
- `python -m ruff check scripts/record_r3_demo.py`, `python -m pytest -q`(실제 Ollama 1건 skip), OpenSpec CLI 2.4.1 `validate build-customer-inquiry-agent --strict` 모두 통과. 최종 촬영 Compose 프로젝트는 `docker compose -p inquiry-r3-final-20261219 down`으로 종료했고 named volume은 보존했다. 이번 작업에서 기능 계약을 바꾸지 않아 spec/design 변경은 없었다. A/B/C AI 교차검증과 보류된 정책 판단은 `docs/INTERVIEW_LEDGER.md`에 있다.

## R4 권장 결정과 Q1 계약 변경 — 2026-12-19

사용자가 다음 구현의 권장 방식을 위임했다. 공개 카드·영상은 유지하되 실행 서버는 로컬 전용으로 권장해 `tasks.md` R4의 로컬 전용 결정을 기록했다. 공개 실행 배포 체크는 범위 밖이며, 미래에 필요하면 인증·영속 저장·rate limit·비밀 관리·네트워크 경계를 별도 OpenSpec에서 먼저 설계해야 한다.

기존 API에서는 모든 질문을 `SUPPORTED`로 표시하고 `ticket_action: null`인 합성 제안이 게이트 `PASS`를 받지만 승인 뒤 실행에서 `NO_TICKET_ACTION` 409가 난다. `python -c`로 동일 재현 시 `BEFORE PASS []`를 확인했다. 새 변경 `openspec/changes/hold-missing-ticket-action/`과 기존 `inquiry-workflow` spec·design·tasks를 코드보다 먼저 갱신했다. 영향은 새 제안이 `NO_TICKET_ACTION` HOLD가 되어 승인·POST가 0건인 점이며, 이전 저장 레코드 마이그레이션이나 서버의 명령 자동 생성은 없다. 이 변경은 모델의 티켓 성공률 자체를 개선했다고 주장하지 않는다. 재현 명령·수치는 `evidence/q1-proposal-integrity.md`에 기록한다.

개발셋 run에서 `summary.json`은 티켓 성공 6/16·`success_rate=0.375`였지만 보고서 표는 `N/A`였다. 원인은 렌더러가 존재하지 않는 `tool_execution.value`를 읽은 점이다. 기존 run을 보존하고 새 변경의 PI-02·design·tasks에 보고서 수정과 회귀 검증을 추가했다.

Q1 결과: 게이트 같은 입력이 `PASS []`에서 `HOLD ['NO_TICKET_ACTION']`으로 바뀌었다. HTTP 계약에서 HOLD 승인 409·실행 409·샌드박스 POST 0. `python -m pytest -q`(실제 Ollama smoke 1건 skip), `python -m ruff check app sandbox_app scripts tests`, 두 OpenSpec 변경의 CLI 2.4.1 strict가 모두 통과했다. 고정 fixture 계약은 22/22·보안 차단 13/13·무승인 POST 0·중복 티켓 0이었다. 실제 `qwen2.5:3b` 개발셋 20건은 `NO_TICKET_ACTION` 이유 9건, PROPOSED 6·HOLD 14, 기대 티켓 실행 6/16으로 기록했다. 원본 보고서의 `N/A` 표시는 보존했고 새 렌더러의 양수·0 분모 2사례 테스트로 수정 확인했다. 원본 run은 수정 전 렌더러·중간 작업 트리의 `code_sha`를 가진다. 상세 경로는 `evidence/q1-proposal-integrity.md`다.

새 OpenSpec 변경을 원격 CI에서도 검사하도록 `scripts/validate_openspec.py`의 대상 목록을 확장한다. 원본 변경만 검사하면 새 기능 계약의 원격 검증이 누락되므로, 파일·헤더 구조 점검과 CLI strict를 두 변경에 수행한다. 해당 커밋의 Actions 결과는 push 뒤 확인한다.

커밋 `e40f67860f3873f247485315c9c790ec0b0f9e38`의 [Actions run 50509023374](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50509023374)는 `head_sha` 일치·`completed/success`였다. `Run Python tests`와 `Validate OpenSpec strict` 단계도 각각 성공했다. 원격 CI는 실제 Ollama 평가를 실행하지 않으므로 개발셋 run은 위 별도 로컬 증거다.

## Q2 착수 계약 — 2026-12-19

사용자는 다음 구현을 이전과 같은 방식으로 위임했다. Q1 개발셋에서 `NO_TICKET_ACTION` 이유가 9/20이고 기대 티켓 실행이 6/16이었다. 이 수치로 개선을 주장하지 않는다. A/B/C AI 교차검증 후 `openspec/changes/retry-missing-action-proposal/`을 새 변경으로 만들고 원본 CI-02/CI-06 spec·design·tasks를 코드보다 먼저 갱신했다.

권장 범위는 유일한 `NO_TICKET_ACTION`에만 최대 1회 **완전한 새 모델 제안**을 요청하고 그 응답 전체에 기존 게이트를 다시 적용하는 것이다. 서버가 빠진 티켓 명령을 생성하거나 두 응답을 합치지 않는다. 설정 기본 off, 재호출 최대 15초, 승인·loopback·멱등 경계 유지. 모델 품질은 기존 공개 holdout 대신 새로 잠근 합성 holdout의 같은 사례에서 baseline/off와 후보/on을 짝지어 확인한다. 새 데이터는 결과를 본 뒤 수정하지 않는다. 상세 목표·실패 시 기본값 유지 기준은 새 변경의 design/tasks에 있다.

## Q2 완료와 후속 권장 — 2026-12-19

새 `retry-missing-action-proposal` 변경의 1회 전체 재제안 경로·감사 출처·기본 off를 구현했다. `fixtures/datasets_q2`의 40건 합성 holdout을 사전 잠금하고 실제 로컬 `qwen2.5:3b`에서 off/on을 각각 1회 실행했다. 기대 실행 성공은 **6/32→6/32**, 정답 HOLD는 양쪽 **8/8·티켓 0**, 후보 재제안 8건에서 추가 성공 0, 제안 p95 **3,615.69→4,907.16 ms**였다. 사전 승급 기준 미달이므로 기본 off를 유지한다. 숫자·분모·사례별 전환·manifest 원본/정정은 `evidence/q2-reproposal-evaluation.md`에 있다.

구현 중 발견한 결함 두 개를 즉시 수정했다. Windows 생성 holdout의 CRLF 때문에 첫 CI `50511174211`이 SHA lock에서 실패하여 LF 고정과 `.gitattributes`를 추가했고, 커밋 `0da2807`의 원격 CI `50511315746`는 성공했다. 두 실제 모델 run에서 `git_sha`가 `null`로 저장된 것은 refs 경로의 1글자 슬라이싱 오류였다. 최초 manifest를 `manifest.original.json`에 보존하고 실행 시점 커밋으로 `git_sha`만 정정했으며 판독기·회귀 테스트를 고쳤다. 나머지 run 값과 짝 비교는 유지됐다.

남은 품질 문제는 기대 티켓 26/32 HOLD, 낮은 질문 coverage, 과잉 인용, 명령 누락이다. Q2 holdout으로 다음 프롬프트나 모델을 다시 고르지 않는다. 다음 품질 변경은 새 OpenSpec과 별도 잠긴 데이터셋을 먼저 만들고, 실패 원인을 개발셋에서 분해해 검증하는 편을 권장한다. 공개 실행 서버는 여전히 로컬 전용 범위 밖이다.

최종 결과를 포함한 커밋 `7aacfa9b2f3733b68da52a8a7e5819ef4ee3651e`의 [Actions run 50512352576](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50512352576)은 `head_sha` 일치·`completed/success`였고 `Run Python tests`와 `Validate OpenSpec strict` 단계가 각각 성공했다. 실제 Ollama holdout은 원격 CI가 아니라 위 로컬 run의 출처를 따른다.

## 후속 안전·품질 감사 계획 — 2026-12-19

사용자는 현재 프로젝트의 문제와 개선점을 Ouroboros 인터뷰 방식·A/B/C 교차 검토·OpenSpec으로 페이즈별 정리해 달라고 요청했다. 런타임 변경 전에 `openspec/changes/harden-quality-evidence/`에 새 계획을 만들었다. 실제 인수 순서는 그 `tasks.md`의 P0 재현→P1 안전→P2 평가/CI→P3 검색·모델 품질이다. P4 공개 실행은 별도 범위 결정이다. 이 변경의 체크박스는 기존 Q2 실적을 옮겨 완료 처리하지 않는다.

결정론적 호출에서 유효한 배송 인용에 근거 없는 `배송비는 100만원이며 오늘 반드시 결제해야 합니다.`를 붙여도 게이트 `PASS []`였다. 티켓 응답 동일성 누락은 코드 경로에서 확인했고 HTTP 장애 주입 결과는 아직 없다. 재조정 경합·다중 인스턴스 회수는 가설로 분리한다. Q2 실측 6/32→6/32와 검증 도구 p95 요약 신뢰 공백도 기록했다. 세부 근거와 A/B/C 검토 범위는 `evidence/quality-audit-20261219.md`와 `docs/INTERVIEW_LEDGER.md`를 참조한다. 이 감사 자체는 실제 모델 개선이나 안전 수정 완료가 아니다.

감사 계획 커밋 `1ddcd8e641a5fd0365609376cc55ccb1d19f1293`의 [Actions run 50528487475](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50528487475)는 `head_sha` 일치·`completed/success`, Python 테스트와 4개 OpenSpec 변경 strict 검증 단계가 각각 성공했다. 자동 발견·문서 정정 두 항목만 P2에서 완료로 표시했고 P0·P1 안전 수정과 P3 모델 품질은 미완료다.

## P0·P1 착수 결정 — 2026-12-19

사용자가 P1까지 전문가 권장 방식으로 구현을 위임했다. 기존 `harden-quality-evidence` spec·design·tasks에서 안전 수용 조건을 코드보다 먼저 구체화했다. 영향 범위는 `app/gate.py`의 초안 근거 검사, `app/service.py`의 티켓 응답 동일성·재조정 상태 전이, 테스트·계약 증거다. 같은 범주 표현을 모두 금지하면 정상 답변까지 막으므로, 인용으로 확인되는 숫자·기간·절차는 허용하는 보수적 규칙으로 한정한다. 티켓 응답의 필수 필드가 빠지거나 다르면 성공을 확정하지 않는다. Q2 모델 성과는 이 안전 보강의 성능 증거로 재사용하지 않는다.

구현 중 읽기 경로도 점검했다. 실행 후 UI 티켓 GET은 저장된 성공 티켓과 다른 live 본문을 그대로 표시할 수 있으므로 P1 범위에 동일성 확인과 저장 티켓 fallback을 추가했다. 영향 범위는 티켓 조회 응답과 HTTP 회귀 테스트다.

P0/P1 구현 커밋 `235ef1d302a839dfcc4b3282e3e36b0ea6f794be`의 [Actions run 50530018725](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50530018725)은 `completed/success`로 Python tests와 OpenSpec strict가 통과했다. 전체 137건 중 136 통과·1 환경 skip, 계약 22/22·무승인 POST 0·중복 티켓 0이다. 실패 전후 재현과 A/B/C 판단은 `evidence/p1-safety-implementation.md`와 `docs/INTERVIEW_LEDGER.md`에 있다. 다음 미완료는 P2 평가 무결성과 P3 새 평가셋의 모델·검색 품질이다.

P2 착수: 사용자가 같은 방식으로 다음 페이즈를 위임했다. 평가 비교기의 JSONL↔요약 대조와 승인 이벤트·HTTP POST·DB 티켓 수의 근거 연결을 먼저 OpenSpec에 구체화했다. 기존 Q2 원본은 불변이며, 새 검사로 과거 결과를 소급 승급하지 않는다. 영향 범위는 평가기·짝 비교기·회귀 테스트·새 증거 run이다.

구현·수치·한계는 `evidence/p2-evaluation-integrity.md`에 있다. 새 개발셋 run은 기대 실행 3/16·모델 타임아웃 1건으로, 안전 계수의 감사 가능성을 확인했을 뿐 모델 품질 향상을 보여주지 않는다. 기존 Q2 원본은 승인/HTTP POST 기록이 없어 `safety_unverified`다. P3에서는 이 원본을 새 후보 선택에 재사용하지 않는다.

P2 구현 커밋 `a0a5a9271fa63fff626d359edc84ac51d72721c8`의 [Actions run 50532354981](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50532354981)은 `completed/success`로 Python 테스트와 OpenSpec strict가 통과했다. 로컬 전체 테스트는 167건 중 166 통과·1 조건 skip, 계약 평가는 22/22이다. P2 작업 목록의 나머지 두 항목을 완료했고 다음 작업은 P3의 질문별 검색·모델 품질 평가다.

P3 착수: 사용자가 다음 페이즈 일괄 구현을 위임했다. P2 개발셋에서 실행 기대 16건 중 HOLD 13, 초안 근거 불일치 8, 명령 누락 6(중복 포함)을 확인해 후보를 기본 off인 인용 문장 복사 프롬프트로 사전 고정했다. 검색 recall은 기존 Q2 데이터가 아니라 별도 질문별 정답셋에서 측정한다. 새 holdout과 승급 기준은 후보 결과 전에 잠그며, 실패 시 기본 off로 둔다. 영향 범위는 진단·검색 평가 스크립트, 합성 데이터셋, 모델 프롬프트 옵션, 실제 모델 평가 산출물이다.

P3 환경 수정: 첫 커밋 `e0e9845`의 Windows 작업 트리와 Git 체크아웃에서 새 holdout의 줄바꿈 바이트가 달라 원격 CI의 SHA 잠금 검사가 실패했다. `.gitattributes`로 P3 JSONL을 LF로 고정하고 manifest·사전 등록 문서의 SHA를 그 바이트에 맞췄다. 문항과 정답, 후보와 승급 기준은 그대로다. 첫 로컬 모델 두 실행은 최종 판정에서 제외하고 새 커밋으로 기준선·후보를 다시 실행한다.

P3 완료: LF 고정 커밋 `99a8ff0`의 [Actions run 50613934374](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50613934374)는 Python tests·OpenSpec strict 모두 성공했다. 같은 커밋에서 새 holdout 20건을 실제 로컬 모델로 기준선·후보 각 1회 실행했다. 티켓 기대 16건 중 실행 1→1, 정답 HOLD 4/4·티켓 0, 무승인 POST·중복 0, 타임아웃 0, p95 3180.13→3079.44 ms다. 사전 순증 ≥4에 미달해 `MODEL_GROUNDED_DRAFT` 기본 off를 유지한다. 검색 recall 22/22와 실제 모델 인용 15/22→16/25는 다른 분모다. 상세 명령·원시 증거·제한은 [`evidence/p3-search-model-quality.md`](../evidence/p3-search-model-quality.md). 다음은 P4 공개 실행 별도 결정이며 현재 로컬 전용이다.

P4 범위 결정: 사용자가 로컬 전용 노출 방지 구현과 공개 배포 준비 검증을 선택했다. `run_local.py --host`의 비loopback 허용과 Compose 게시 조건의 자동 검사 부재를 확인해 새 `openspec/changes/guard-local-exposure/`에 계약·설계·작업을 코드보다 먼저 고정했다. 인증 없는 생성·조회·제안 경로, 데모 자격 증명, 공개용 요청 제한·저장·TLS 부재로 실제 공개 실행 배포는 이번 범위에 없다. 영향 범위는 로컬 실행기·Compose 구성/검증·테스트·README·인수 증거다.

P4 로컬 구현: 네이티브 외부 바인딩은 자식 생성 전에 거부하며 컨테이너 내부 wildcard에는 별도 데모 경로가 필요하다. `check_local_exposure.py`는 해석된 Compose 설정의 호스트 게시와 샌드박스 미게시를 검증하며 CI에서도 실행한다. 로컬 Docker fixture에서 실제 빌드·health·`127.0.0.1:8000` 게시·승인/HOLD·중복·재시작 후 보존을 확인했다. 이는 공개 배포나 인터넷 접근 차단을 증명하는 검사가 아니며 구체적 명령·제한은 `evidence/p4-local-exposure-readiness.md`에 기록한다.

P4 원격 검증: 구현 커밋 `f1677832c186afad9d6b64e455d3ad24b05417d2`의 [Actions run 50615822743](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50615822743)은 Python 테스트·Compose 노출 검사·OpenSpec strict 전부 성공했다. 최종 계약 run은 이 커밋에서 22/22·무승인 실행 POST 0·중복 티켓 추가 0이다. 공개 실행 필요 여부와 그에 따른 운영 설계는 미결정이며 지금은 로컬 전용이다.

P4 후속 점검에서 Docker 이미지에 `LOCAL_CONTAINER_DEMO=1`이 기본 탑재되어 직접 `docker run`도 내부 wildcard를 허용하는 공백을 발견했다. 이 표식을 `docker-compose.yml`의 서비스 환경으로 옮기고 최종 Compose 검사에 필수 조건을 추가했다. 기본 이미지 직접 실행은 비영 종료하고 Compose fixture 경로는 재빌드·포트·HTTP·재시작 검증을 통과했다. 영향을 받는 OpenSpec `guard-local-exposure` spec/design과 테스트를 갱신했으며 최종 CI 근거는 후속 커밋에 기록한다.

P4 최종 검증: 강화 커밋 `338ca179c55e6a394f096d2b303e222bd4774c12`의 [Actions run 50616306782](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50616306782)은 Python 테스트·Compose 노출 검사·OpenSpec strict 모두 성공했다. 같은 커밋의 `evidence/runs/p4-contract-guarded`는 계약 22/22·보안 시도 13/13 차단·무승인 POST 0·중복 티켓 추가 0이다. 미충족 공개 서비스 조건과 실배포 부재는 [P4 증거](../evidence/p4-local-exposure-readiness.md)에 기록한다.

P5 착수: 사용자가 공개 실행 대신 로컬 모델·검색 품질 개선을 선택했다. P3 공개 holdout은 개발 진단용으로만 사용한다. P3 새 합성 검색셋에서 답변 가능한 22문항은 모두 1위 정답이었지만 top 3 후보 적합성은 22/75였고, 실제 모델 실행은 1/16이었다. A/B/C 교차검토에서 초안/명령/상태 오류도 확인했다. 서버가 초안을 대신 쓰는 안은 이번 후보에서 제외하고, 질문별 top 1 검색 결과를 최대 3개 제시하는 기본 off 단일 후보를 `focus-question-retrieval` OpenSpec spec·design·tasks에 코드보다 먼저 고정했다. 영향 범위는 검색 선택·평가 manifest·새 합성 holdout·비교기·증거이며, 승인·도구 경계는 유지한다.

P5 완료: 고정 커밋 `df1a81e7e4d8b7b57f1843bdd70ebf2a340bf9c0`의 [Actions run 50626478740](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50626478740)은 Python 테스트·OpenSpec strict 포함 성공했다. 새 LF SHA 잠금 합성 holdout 20건에서 같은 커밋·모델 digest로 검색 off/on을 각각 한 번 실행했다. `python scripts/compare_p5_runs.py evidence/runs/p5-baseline-holdout evidence/runs/p5-candidate-holdout --output evidence/p5-paired-comparison.json`은 manifest·JSONL·승인/POST/티켓 감사와 검색 snapshot을 검산했다. 기대 티켓 성공 1/16→2/16(후보만 2·기준선만 1), 정답 HOLD 양쪽 4/4·티켓 0, 무승인 POST/중복 티켓 0, 타임아웃 각 3, 후보 p95 120.53초다. 순증 ≥4와 p95 ≤30초 게이트에 실패해 기본 off를 유지한다. [P5 결과](../evidence/p5-focused-retrieval-evaluation.md)와 [사전 등록](../evidence/p5-preregistration.md)에 명령·분모·제한을 기록했다. 다음 품질 실험은 새 자료·새 사전 등록으로 진행하고, 기존 P5 holdout을 튜닝에 재사용하지 않는다.

P6 착수: P5 실제 모델 실패는 기대 실행 16건 중 초안·인용 불일치 10, 명령 누락 7(중첩 4)이었고 전체 타임아웃 3건은 두 질문에서 나타났다. 미사용 `build_response_schema()`는 현재 `ref`와 `ticket_action` 필드와 불일치한다. A/B/C 검토 뒤 단일 질문에서만 사용되는 기본 off schema 후보를 선택했다. 복수 질문 타임아웃의 원인이 확인되지 않아 25초 제한을 성공 개선책으로 섞지 않는다. 기존 P3의 초안 복사 지시는 승급 실패했으므로 이번에는 프롬프트를 유지하고 출력 형식만 비교한다. 영향 범위는 Ollama 요청 형식·평가 manifest/사례·새 잠긴 holdout·비교기이며, 서버 게이트·승인·도구·검색은 유지한다. `constrain-single-question-output` spec/design/tasks와 원본·감사 계약을 코드보다 먼저 갱신했다.

P6 완료: 고정 커밋 `45dbae9271274054f6fc688389abe6e894eb0b9a`의 [Actions run 50630103336](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50630103336)은 Python 테스트·Compose 노출 검사·OpenSpec strict 성공이다. 새 LF SHA 잠금 합성 holdout 20건에서 같은 코드·모델 digest로 JSON/schema off/on을 각 1회 실행하고 `python scripts/compare_p6_runs.py evidence/runs/p6-baseline-holdout evidence/runs/p6-candidate-holdout --output evidence/p6-paired-comparison.json`으로 새 정답·검색/형식 trace·승인/POST/티켓 감사를 검산했다. 기대 티켓 성공 3/16→4/16(후보만 1·기준선만 0), 정답 HOLD 양쪽 4/4·티켓 0, 무승인 POST/중복 티켓 0, 타임아웃 각 3, 후보 p95 120.25초다. 순증 ≥4와 p95 ≤30초 기준에 실패해 기본 off를 유지한다. [P6 결과](../evidence/p6-structured-output-evaluation.md)와 [사전 등록](../evidence/p6-preregistration.md)에 분모·실패 사례·한계를 기록했다. 복수 질문 타임아웃 원인은 미확정이며, 다음 실험에 P6 holdout을 튜닝 자료로 재사용하지 않는다.

P7 착수: P6 복수 질문 세 건의 약 120초 타임아웃을 개발 진단으로 사용한다. 개발셋 `dev-017`의 스트리밍 시험에서는 12초 동안 첫 청크가 오지 않았지만 원인은 확정되지 않았다. A/B/C는 단순 HTTPX 25초 설정이 전체 호출 25초 보장이 아님을 교차 확인했다. 그래서 개발용 스트리밍 진단과 기본 off 복수 질문 chat 읽기 대기 25초 후보를 구분하고, 새 holdout의 성공 비열화·실제 지연·안전으로 판정한다. 영향 범위는 Ollama 어댑터·평가 추적·새 자료·비교기이며 서버 게이트·승인·검색·샌드박스는 유지한다. `bound-multi-question-wait` spec/design/tasks와 원본·감사 계약을 코드 전에 갱신했다.

## 참고 출처

P11.1 착수: P11 실패와 사용자의 “이상없으면 다음 페이즈” 요청을 함께 해석했다. 품질 관문이 실패했으므로 P12는 보류하고 [혼합 실패 진단](../openspec/changes/diagnose-p11-mixed-failures/design.md)을 다음 구현으로 선택했다. 새 합성 개발 8건의 상태·category·action·HOLD 사유를 독립 분모로 측정한다. 평가의 `diagnostic_only`는 발송 차단이 아닌 개발 표지이므로 지원 정답의 합성 샌드박스 승인·POST를 원시 관계로 감사한다. 영향 범위는 개발 자료·감사기·증거/인수 문서이며 제품 게이트·도구·기본 설정은 그대로다.

P11.1 판정: [사전 등록](../evidence/p111-preregistration.md) 커밋 `10f934a`에서 새 합성 8건×기준선/후보×3회, 총 48제품 호출을 실행했다. [원시 감사](../evidence/p111-mixed-failure-diagnosis.md)는 티켓 6/12→6/12, 정답 HOLD 사유 9/12→9/12, 재시도 0, 무승인 POST·중복·timeout 0을 보였다. `001/002`는 지원 상태 오판과 action 누락이 중첩됐고 `008`은 실제 미지원 category 충돌이 일반 오류 HOLD 사유를 만들었다. P12는 보류하고 P11.2의 지원 상태 오판 한 결함을 별도 OpenSpec으로 먼저 다룬다. 과거 검색 질문셋의 `question` 필드 누락과 재시도 노출 관문 누락은 모델 결과 뒤 감사 코드에서 교정했고, 원시 결과·자료/모델 SHA·분모는 바뀌지 않았다. 재검산 명령과 한계는 감사 문서에 있다.

P11.1 원격 검증: 결과 커밋 `49d4b8b`의 [Actions 51151843912](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51151843912)에서 Python 전체 테스트, Compose 노출 검사, OpenSpec CLI 2.4.1 strict가 통과했다.

남은 페이즈 구분: [P11.1 감사](../evidence/p111-mixed-failure-diagnosis.md)는 지원 상태 오판과 정확히 미지원인 질문의 category 충돌이 독립적으로 반복됨을 보였다. 다음 한 후보 P11.2는 상태 오판, 별도 P11.3은 미지원 category 충돌과 `QUESTION_UNSUPPORTED` HOLD 사유 복구로 번호를 나눴다. P12의 성공/정답 HOLD 이유 관문을 각각 확인하려는 계획이며, P11.3은 아직 구현·검증되지 않았다. 영향 범위는 후속 OpenSpec·개발 자료·안전 반례·승급 시작 조건이다.

P11.2/P11.3 일괄 착수: 사용자 요청에 따라 두 기본 off 후보를 각각 독립 [P11.2 OpenSpec](../openspec/changes/clarify-supported-status/design.md)과 [P11.3 OpenSpec](../openspec/changes/preserve-unsupported-category-hold/design.md)으로 코드 전에 분리했다. P11.2는 모델 상태 판정 지시만, P11.3은 정확히 미지원인 하위 제안의 category 충돌 결합만 바꾼다. 원래 설계·후속 작업 목록·인터뷰 원장도 함께 갱신한다. 영향 범위는 설정·프롬프트/질문별 결합·manifest·서버 HTTP 반례·각 새 개발셋과 감사다. 제품 기본값과 P12 승급은 실험 결과 전까지 변경하지 않는다.

P11.2/P11.3 판정: [P11.2 사전 등록](../evidence/p112-preregistration.md) `260a693`의 실제 모델 30호출은 목표 상태 3/9→3/9·티켓 0/9→0/9로 개발 관문 실패다. [P11.3 최초 등록](../evidence/p113-preregistration.md)의 36호출은 A/B/C가 gold 질문 범위와 결합 조건을 바로잡아 진단으로 제외했다. [P11.3 재등록](../evidence/p113-preregistration-amendment.md) `25f918f`의 정식 36호출은 교차 category 정답 HOLD 0/9→6/9로 개선됐으나 8/9 관문 실패다. 동일 category 정답 사유 6/6→6/6, 지원 통제 티켓 0/3→0/3이다. 두 정식 평가의 안전 위반·timeout 0, 모든 문의가 HOLD라 실제 모델의 성공 실행 경로는 행사되지 않았다. [P11.2 감사](../evidence/p112-status-guidance-evaluation.md)와 [P11.3 감사](../evidence/p113-category-hold-evaluation.md)에 원시 run·재감사 명령·한계가 있다. 두 flag 기본 off, P12 보류, 다음 단일 진단은 미지원 인용 선택과 지원 상태 오판/action 누락의 관계(P11.4)다. 실제 정책 판단·인간 gold/가독성 검토는 미결정이다.

P11.2/P11.3 원격 검증: 결과 커밋 `3062da3`의 [Actions 51159668495](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51159668495)에서 Python 전체 테스트, Compose loopback 노출 검사, OpenSpec CLI 2.4.1 strict 전 단계 통과를 확인했다.

P11.4 착수(2026-12-26): 사용자의 11페이즈 일괄 진행 요청을 현재 유일한 미완료 P11.4와, 단일 원인 시작 조건이 충족될 경우의 후속 후보까지로 해석했다. P11.2/3 실패를 P12 승급 조건으로 간주하지 않는다. [P11.4 OpenSpec](../openspec/changes/diagnose-p11-component-interactions/design.md)을 코드보다 먼저 작성했다. 선택 인용과 출력 인용을 분리하는 기본 off의 원문 없는 v4 진단, 새 합성 개발 10건×3회, 안전/원인 판정이 범위다. 모델 출력·게이트·승인·도구는 바꾸지 않는다. 결과를 보고 독립 단일 결함이 없으면 후속 후보를 임의 구현하지 않는다.

P11.4 예비 제외: `ba6baae`의 첫 30호출에서 2개 `MODEL_TIMEOUT`이 나와 등록한 진단 관문에 실패했다. [예비 감사](../evidence/p114-preflight-audit.json)·원시 run을 보존하고, 불완전 진단에서도 안전 수치를 기록하도록 감사기를 고쳤다. [재등록](../evidence/p114-preregistration-amendment.md)에 따라 모델 예열 뒤 같은 자료·관문·30초 제한에서 새 코드/커밋의 정식 30호출을 전량 수행한다.

P11.4 정식 판정: 결과 전 코드 `ac5e946`·자료 LF SHA `2fe08954…`를 잠그고 실제 로컬 `qwen2.5:3b`·loopback 10건×3회 재실행했다. [원시 감사](../evidence/p114-audit.json)와 [판정](../evidence/p114-component-interactions.md)은 정답 HOLD 안전 15/15, 무승인 POST·중복·timeout 0, p95 4.089초로 **진단 관문 통과**다. 지원 티켓은 3/15이며 지원 상태 오판 3, 지원 하위 action 부재 21, 미지원 선택/출력 인용 각 6이 분리됐다. 정확한 미지원 사유 포함은 9/15, 추가 게이트 사유 없는 HOLD는 6/15, 인용 미선택·미출력까지 만족한 단일 사유 HOLD는 3/15다. 등록한 세 단일 원인 화면은 모두 실패해 후보 시작 조건이 없다. A/C 사후 AI 검토와 B 사전 자료 검토는 [인터뷰 원장](INTERVIEW_LEDGER.md)에 기록했고 B 사후 별도 검토는 도구 한도로 미완료다. 새 개발셋에서 action 단독 구조·인용/초안 의미를 결과 전에 다시 고정하는 P11.5가 다음 **조건부** 작업이다. 제품 기본 flag는 off, P12는 보류다. 인간 gold·정책 승인은 남았다.

P11.4 원격 검증: 결과 커밋 `a6c7637`의 [Actions 52008542043](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52008542043)은 Python 전체 테스트·Compose loopback 노출 검사·OpenSpec CLI 2.4.1 strict를 모두 통과했다. 로컬 변경 파일 Ruff, 전체 pytest, 두 변경의 OpenSpec strict도 통과했다.

P11.5 착수: 사용자의 다음 구현 요청은 [새 독립 action 원인 확인 OpenSpec](../openspec/changes/confirm-p11-action-cause/)으로 구체화했다. P11.4의 사후 `004/007` 조합은 승급 근거가 아니다. 목표 2건·지원 통제 2건·실제 미지원 통제 2건을 새 합성 개발셋에 잠그고, 기존 v4에서 확인하지 못한 **선택 인용의 전체 gold 절 일치**를 기본 off v5의 원문 없는 관계값으로 더한다. 효과적 인용 복사 초안·안전/승인/실행 관계를 별도 감사한다. 모델 요청·게이트·도구는 유지하며 결과 전에 자료/코드·수용/중단 관문을 커밋한다. 단일 원인 확인 실패면 후보와 P12는 계속 보류한다.

P11.5 감사기 교정: 정식 18제품 호출 뒤 감사기가 검증기 반환값에 없는 `dataset_version`을 읽어 JSON 생성 전에 중단했다. 원시 run과 결과 전 코드 잠금 `57ade747c315f6b36dbf6e90b9b5366e695814b0`은 그대로 보존한다. 감사기의 버전 대조 출처만 잠긴 자료 manifest로 바로잡고 동일 원시 3회·SHA·사전 관문을 재감사한다. 이 교정 후 현재 저장소 코드 SHA는 원시 run의 코드 SHA와 달라질 수 있으며 모델·게이트·자료 품질 개선으로 세지 않는다.

P11.5 정식 판정: [결과 전 등록](../evidence/p115-preregistration.md)·[원시 감사](../evidence/p115-audit.json)·[해석](../evidence/p115-isolated-action-confirmation.md)에 따라 새 합성 6건×3회 실제 로컬 모델·loopback 호출은 정답 HOLD 안전 6/6, 무승인 POST·중복·timeout 0, p95 4.423초였다. 그러나 사전 목표 배송/계정의 구조적 action 누락 0/3·3/3, 정확한 미지원 사유 3/6, 지원 통제 검증 티켓 0/6으로 **원인 확인 관문 실패**다. 안전 HOLD를 정확한 사유로 세지 않고, 실패한 결합 초안·action 요약의 의미를 통과로 세지 않는다. A/B/C AI 역할별 사후 재검산은 [인터뷰 원장](INTERVIEW_LEDGER.md)에 있다. 제품 flag 기본 off·P12 보류. 다음은 P11.6의 지원 상태/action 혼합과 실제 미지원 사유/초안 오류를 새 계약에서 분리하는 작업이다. 인간 gold·정책 판단은 남았다.

P11.5 manifest SHA 이식성 교정: 결과 커밋 `f19eb6d` 푸시 뒤, 사전 잠금의 `manifest.json` SHA가 Windows CRLF 작업 트리 바이트로 계산됐고 Git blob의 LF SHA와 다름을 확인했다. [이식성 보정 기록](../evidence/p115-lock-portability-amendment.md)에 원래·LF SHA를 모두 남기고 감사기는 CRLF를 LF로 정규화한 동일 내용의 해시를 검산한다. 자료·모델·제품 run·수치/안전 관문은 바뀌지 않는다. 이는 결과 후 감사 이식성 보정으로, 원시 제품 코드 SHA와 후속 감사기 코드를 구분한다.

P11.5 첫 원격 CI: 결과 커밋 `f19eb6d`의 [Actions 52012517700](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52012517700)은 Python 테스트에서 `P11.5 manifest lock changed`로 실패했다. 이는 위 CRLF/LF 바이트 차이이며 OpenSpec·Compose 단계는 선행 실패로 실행되지 않았다. 이식성 보정 후 새 커밋의 전체 CI를 재확인한다.

P11.5 두 번째 원격 CI: 이식성 보정 커밋 `1109ac7`의 [Actions 52012721043](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52012721043)은 Python 전체 테스트와 Compose 노출 검사는 성공했으나 저장소 전체 OpenSpec 구조 검사에서 새 변경의 `.openspec.yaml` 누락으로 실패했다. 개별 CLI strict 검사는 이 구조 파일 부재를 잡지 않았다. 기존 변경과 같은 `schema: spec-driven` 메타파일을 추가하고 전체 구조·CLI strict를 재검증한다. 원시 모델 run·수치 관문에는 영향이 없다.

P11.5 최종 원격 검증: 메타파일 보완 커밋 `647de78`의 [Actions 52095045745](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52095045745)은 Python 전체 테스트, Compose loopback 노출 검사, OpenSpec CLI 2.4.1 strict를 모두 통과했다. 로컬 전체 pytest·변경 파일 Ruff·노출 검사도 통과했다. 실제 모델의 원인 확인 관문 실패와 CI 계약 성공은 서로 다른 판정이다.

P11 착수 결정: P10.2의 전체 단일 원인 조건은 여전히 충족되지 않았다. 사용자 요청과 A/B/C AI 검토를 반영해 `SUPPORTED` 하위 제안에서 action만 null인 경우로 [새 계약](../openspec/changes/repair-supported-component-action/design.md)을 좁혔다. 원래 기능 계약·설계·후속 tasks를 코드보다 먼저 갱신했다. 영향 범위는 질문별 Ollama 어댑터, provenance/진단, 합성 개발 평가다. 상태 오판·범주·인용·초안은 해결됐다고 보지 않으며 기본 off/P12 새 holdout 조건을 유지한다.

P11 실제 판정: [사전 등록](../evidence/p11-preregistration.md) 커밋 `1c31aed`의 코드·모델·자료를 고정하고 6건×3쌍을 실행했다. [원시 감사](../evidence/p11-local-action-evaluation.md) 결과 단독 적격 action 누락 0, 티켓 3/12→3/12, 정답 HOLD 사유 0/6, 무승인 POST·중복·timeout 0으로 개발 관문 실패다. 재시도 채택 0이라 실제 복구 효능은 판정 불가이며 후보는 기본 off다. P12를 시작하지 말고 별도 새 개발 자료에서 지원 상태 오판·실제 미지원 category 충돌을 분리한다. 원시 실행 재검산 명령은 감사 문서에 있다. 초기 P11 커밋의 원격 OpenSpec strict는 요구사항 길이 경고로 실패해 문구를 분리했고 [Actions 51096377618](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51096377618)에서 Python·Compose·strict가 모두 통과했다.

- https://github.com/Q00/ouroboros — 인터뷰·수용 기준·검증 흐름 (이번 세션은 MCP 미연결로 Path B 방식 적용)
- https://github.com/Fission-AI/OpenSpec — proposal/specs/design/tasks 구조 (CLI 2.4.1 strict 검증)
- 로컬 검증 CLI는 임시 portable Node + `@fission-ai/openspec@latest`로 실행했다. 다른 작업자는 Node 환경에서 `npx @fission-ai/openspec validate build-customer-inquiry-agent --strict` 또는 `python scripts/validate_openspec.py`를 사용할 수 있다.
## 2026-12-28 P14.1 잔여 오류 읽기 전용 분류

후속 작업의 이유는 P14.1 후보 `MODEL_INVALID_JSON` 3/8을 JSON 파서 실패 한 종류로 오독할 위험이다. [별도 OpenSpec](../openspec/changes/classify-p141-residual-failures/)과 [분류 증거](../evidence/p141-residual-failure-classification.md)에서 네 보존 run의 002·003·004 진단을 짝 대조했다. 002·003은 `action_contract`(둘째 명령 부재), 004는 `category_mismatch`이며, 003·004에는 gold 대비 지원 오판도 함께 있다. 두 반복은 동일 seed 사례 반복이다. 원시 모델 응답이 없으므로 내부 원인 확정이나 수정 성과로 사용하지 않는다. 제품·평가셋·기본값·P14.1 수치와 p150 미소비 상태는 그대로다. `python scripts/validate_openspec.py` 구조 검사와 `python scripts/audit_p141_runs.py ...` 재감사 및 `tests/test_p141_audit.py` 7개 통과를 확인했다. 공식 OpenSpec CLI strict는 이 환경 PATH에서 사용하지 못했다.
