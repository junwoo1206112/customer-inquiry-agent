# 남은 구현 페이즈 — P11 연구 종료 이후

2026-12-27~28 [P15 완결](../openspec/changes/confirm-and-promote-evidence-contract/): 소유자가 인터뷰 3건을 확정([원장](INTERVIEW_LEDGER.md))해 계약을 `owner-approved-2026-12-27`로 승격하고 `RESTRICTED_EVIDENCE_CONTRACT` 기본값을 on으로 승급했다(P12.1·P14.1 관문 근거, 되돌림 `=0`). 테스트 경계(`make_settings` 명시적 off)와 문서 정합성 검증을 갖췄다.

2026-12-27 [P14.1 판정](../evidence/p141-combined-evaluation.md): 수리+계약 결합 후보를 새 잠긴 holdout 8건×기준선/후보 짝 반복 2회(사전 등록 커밋 `72d7e8c`)로 평가해 **전 관문 통과**했다: 완결 순감소 `MODEL_INVALID_JSON` 4/8→3/8·계약 밖 gold 7개 사유 100%·무손실·안전 전 항목·p95 ≤8854.91ms. 수리 회복 1/4(006이 정상 게이트 HOLD로 질적 회복), `repair_invalid` 3/4. 기본값 불변, 다음은 P14.2 수리 기본값 승급 검토(별도 변경)다.

2026-12-27 [P14 판정](../evidence/p140-repair-evaluation.md): 사용자가 ①사람 결정·②모델 품질 라인의 권장 방향 처리를 위임했다([원장](INTERVIEW_LEDGER.md) 기록). ②의 첫 후보로 실패한 질문 컴포넌트의 1회 유계 수리 재시도(기본 off `MODEL_COMPONENT_REPAIR`)를 [별도 OpenSpec](../openspec/changes/repair-failed-question-components/)으로 구현·평가해 **관문 통과**(완결 순감소 5/6→3/6, 무손실, 안전 전 항목). 첫 6 run의 manifest 라벨 결함은 P10.2 선례로 예비 제외·정정 재실행했다. ①의 기본값 승급 검토는 수리+계약 결합 후보의 새 holdout 평가·설치·업그레이드·되돌림 검증이 선행한다.

2026-12-27 [P12.1 판정](../evidence/p121-holdout-evaluation.md): 새 잠긴 합성 holdout 8건×기준선/후보 짝 반복 2회(사전 등록 커밋 `231e16e`)에서 잠금·안전·기준선 계약 사유 0·계약 판정(계약 밖 gold 7개 사유 100%)·**성공 무손실** 관문을 모두 통과했다. 모델이 6/8 사례에서 양쪽 동일하게 `MODEL_INVALID_JSON`을 내 이번 자료의 병목은 계약이 아닌 모델 출력 안정성으로 분리됐다. 기계 관문 통과를 기본값 승급으로 해석하지 않고 정책 미결정·모델 품질·소표본 근거로 off 유지, P13 결정 입력으로 기록했다. holdout은 소비됐다.

2026-12-27 [P12.0.1 판정](../evidence/p1201-gate-order-evaluation.md): P12.0이 실패한 게이트 순서 결함을 [별도 OpenSpec](../openspec/changes/order-contract-verdicts-first/)으로 수정하고 새 합성 6건×기준선/후보×3회를 사전 등록 커밋 `cb1749a`로 잠근 뒤 평가했다. 잠금·안전·기준선 계약 사유 0·**계약 판정 관문(계약 밖 gold 질문 사유 100%)을 모두 통과**했다. 이번 자료의 004·005는 전 호출 `MODEL_INVALID_JSON` 조기 반환임에도 후보 3회 모두 `OUT_OF_EVIDENCE_CONTRACT`를 받아 수정이 실제 제품 경로에서 검증됐다. 기본 off 유지, 다음은 P12.1 새 holdout 짝 평가다.

2026-12-27 [P12.0 판정](../evidence/p120-restricted-evidence-evaluation.md): 서버 소유 제한 근거 계약(기본 off)을 [별도 OpenSpec](../openspec/changes/restrict-evidence-contract-scope/)으로 설계·구현하고 새 합성 6건×기준선/후보×3회를 사전 등록 커밋 `095b8b9`로 잠근 뒤 평가했다. 잠금·안전·기준선 계약 사유 0 관문은 통과, **계약 판정 관문은 004의 계약 밖 질문 2개×3회 `OUT_OF_EVIDENCE_CONTRACT` 누락으로 실패**다. 원인은 모델 오류(`MODEL_INVALID_JSON`) 조기 반환 경로가 게이트의 계약 판정보다 앞서 종료하는 **게이트 순서 결함**이며, 매처 자체는 정확했다(002-2·005는 정확 판정). 003-2 부정 조건 지원 오판이 `MODEL_STATUS_CONTRACT_MISMATCH`로 결정론 표면화된 관측은 측정값이다. 사전 등록 중단 조건에 따라 같은 자료의 후보 재선택·기본값 승급·P12.1 착수는 하지 않았고 P12.0.1에서 순서만 수정했다.

2026-12-26 [P11.6 연구 종료](../evidence/p11-research-closure.md): P11~P11.5의 여섯 잠긴 감사를 기계적으로 교차 검산했다. 안전 관문은 유지됐지만 후보·원인 관문은 모두 실패했다. 반복 문안·새 합성 사례 탐색을 이 연구 라인에서 종료한다. **모델 품질 개선이나 P12 시작을 뜻하지 않는다.** 다음은 합성 데모용 제한 근거 계약을 별도 제품 변경으로 설계한다.

2026-12-26 [P11.5 정식 확인](../evidence/p115-isolated-action-confirmation.md): 새 합성 개발 6건×3회는 정답 HOLD 안전 6/6·timeout 0을 유지했으나 목표 2건의 action 단독 구조는 0/3·3/3이었다. 정확한 미지원 사유 3/6, 지원 통제 티켓 0/6으로 등록 관문도 실패했다. 기본 off·후보 보류·P12 보류다.

2026-12-26 [P11.4 정식 감사](../evidence/p114-component-interactions.md): 새 합성 개발 10건×3회는 안전 진단 관문을 통과했으나 단일 후보 시작 조건을 통과하지 못했다. timeout 2건의 첫 30호출은 [재등록](../evidence/p114-preregistration-amendment.md)대로 제외·보존하고, 예열 뒤 30호출만 정식 분모다. 다음은 결과 전에 잠글 새 독립 원인 확인이며 P12는 보류다.

2026-12-22 P11.2 [상태 후보](../evidence/p112-status-guidance-evaluation.md)는 목표 지원 상태 3/9→3/9·검증 티켓 0/9→0/9, P11.3 [category 후보](../evidence/p113-category-hold-evaluation.md)는 교차 미지원의 정확한 HOLD 사유 0/9→6/9(등록 관문 8/9)이다. 두 개발 관문 모두 실패해 기본값 off·P12 보류다. P11.3 최초 36호출은 gold/결합 범위 보정 전 진단으로 제외하고 재등록 후 새 36호출만 공식 분모로 사용했다.

2026-12-22 [P11.1 혼합 실패 감사](../evidence/p111-mixed-failure-diagnosis.md)에서 새 합성 8건×기준선/후보×3회, 총 48제품 호출을 마쳤다. 지원 상태 오판과 action 누락이 겹친 사례, 실제 미지원 category 충돌을 분리했다. 검증 티켓 6/12→6/12, 정확한 정답 HOLD 사유 9/12→9/12, 실제 재시도 0으로 **개발 관문 실패**였다. 이어진 P11.2/3도 관문 실패다.

기준: 2026-12-21, [P9 잠긴 합성 평가](../evidence/p9-locked-holdout-evaluation.md), 사전 등록 커밋 `5233e19`, 결과 커밋 `b929e20`. P9는 매 반복 기준선 검증 티켓 0/3→후보 2/3, 후보 timeout 0, 정답 HOLD 승인·POST·티켓 0으로 **사전 수치 관문을 통과**했다. 후보의 지원 문의 1건과 정답 HOLD 문의 1건은 각각 두 번 모두 `MODEL_INVALID_JSON`으로 보류됐다. 미지원 질문을 정확히 분류한 증거가 없어 `FOCUSED_RETRIEVAL`, `MODEL_PER_QUESTION`, `MODEL_QUOTE_DRAFT`의 **제품 기본값은 모두 off**다. 현재 공개 실행 서버는 없다.

완료 상태의 단일 진실 원천은 [품질·안전 OpenSpec 작업 목록](../openspec/changes/harden-quality-evidence/tasks.md), 기능 계약은 [원래 OpenSpec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md), 최신 원본은 [P11.5 감사 JSON](../evidence/p115-audit.json)과 `evidence/runs/p115-final-*` 및 [P11 종료 판정](../evidence/p11-closure.json)이다. P10.2 [표시 오류 예비 run](../evidence/p102-preflight-exclusion.md), 최초 `p113-{baseline,candidate}-*`와 `p114-diagnostic-*`는 공식 분모에서 제외한다. P12~P13은 **계획**이며 완료 체크가 아니다. 새 수정·수용 기준은 별도 OpenSpec spec/design/tasks에 결과보다 먼저 고정한다.

## 실행 순서

| 순서·상태 | 목적과 범위 | 시작·완료 기준 |
| --- | --- | --- |
| **P10 · 완료** | 새 합성 개발 5건×3회에서 원문 없는 단계 진단으로 `MODEL_INVALID_JSON`을 분리했다. | `action_contract` 9회, `category_mismatch` 3회, 정상 `QUESTION_UNSUPPORTED` HOLD 3회. [원시 감사](../evidence/p10-composition-diagnosis.md), 사전 등록 코드 `86886c0`. |
| **P10.1 · 완료** | 새 합성 개발 5건×3회에서 모든 검증 가능한 하위 제안의 상태·명령·범주/근거 관계를 원문 없는 v2 진단으로 분리했다. | 지원 정답 티켓 3/9, 정답 HOLD 사유 포함 6/6, `action_contract` 3회. [원시 감사](../evidence/p101-component-relations.md), 사전 등록 코드 `da3f33d`. |
| **P10.2 · 완료** | 새 합성 개발 7건×3회에서 부정형/긍정형 정책 답변과 미지원 혼합 질문을 같은 기본 코퍼스로 검산했다. | 지원 정답 티켓 3/15, 정답 HOLD 사유 3/6, `action_contract` 6·`category_mismatch` 3·독립 게이트 실패. [원시 감사](../evidence/p102-controlled-diagnosis.md), 공식 코드 `ef13b3d`. |
| **P11 · 구현·평가 완료, 관문 실패** | `SUPPORTED` 하위 action null만 다시 제안하는 기본 off 후보와 HTTP 안전 반례, 새 개발 36호출을 [OpenSpec](../openspec/changes/repair-supported-component-action/design.md)에 따라 수행했다. | 단독 적격 누락 0, 티켓 3/12→3/12, 정답 HOLD 사유 0/6. 효과 판정 불가·기본 off. [감사](../evidence/p11-local-action-evaluation.md). |
| **P11.1 · 진단 완료, 관문 실패** | 새 합성 8건×3쌍에서 지원 상태 오판+action 누락과 실제 미지원 category 충돌을 분리했다. [OpenSpec](../openspec/changes/diagnose-p11-mixed-failures/design.md). | 티켓 6/12→6/12, 정답 HOLD 사유 9/12→9/12, 재시도 0, 안전 위반·timeout 0. [원시 감사](../evidence/p111-mixed-failure-diagnosis.md). |
| **P11.2 · 구현·평가 완료, 관문 실패** | 상태 안내 한 문단의 기본 off 후보를 별도 OpenSpec·새 개발 30호출로 평가했다. | 목표 상태 3/9→3/9, 티켓 0/9→0/9. [감사](../evidence/p112-status-guidance-evaluation.md). 개선 없음·기본 off. |
| **P11.3 · 구현·평가 완료, 관문 실패** | 정확히 미지원이고 인용/명령 없는 하위 제안의 다른 category만 완화하는 기본 off 후보를 재등록 개발 36호출로 평가했다. | 교차 category 정답 사유 0/9→6/9이나 8/9 미달, 동일 category 6/6 유지, 통제 티켓 0/3→0/3. [감사](../evidence/p113-category-hold-evaluation.md). 기본 off. |
| **P11.4 · 진단 완료, 후보 시작 조건 실패** | 새 합성 개발 10건×3회에서 상태 오판·action 누락·미지원 선택/출력 인용을 분리했다. [OpenSpec](../openspec/changes/diagnose-p11-component-interactions/)·[판정](../evidence/p114-component-interactions.md). | 정답 HOLD 안전 15/15, 무승인 POST·중복·timeout 0, p95 4.089초. 사전 단일 원인 화면 3종 모두 실패. |
| **P11.5 · 진단 완료, 원인 관문 실패** | 새 합성 6건×3회에서 배송·계정 목표를 사전 지정하고 v5 질문/전체 인용 관계를 확인했다. [OpenSpec](../openspec/changes/confirm-p11-action-cause/)·[판정](../evidence/p115-isolated-action-confirmation.md). | 목표 구조 0/3·3/3, 정확한 정답 HOLD 사유 3/6, 지원 통제 티켓 0/6. 정답 HOLD 안전 6/6·timeout 0. 후보 미시작. |
| **P11.6 · 연구 종료 완료, 후보 없음** | 여섯 잠긴 감사의 SHA·안전·원인/후보 관문을 [기계 판정](../evidence/p11-closure.json)했다. A/B/C가 지원 상태·action·인용/초안·미지원 사유의 혼합 결함과 한계를 교차 검토했다. | 연구 종료 `true`, 후보/P12 준비·품질 개선은 모두 `false`. 새 모델 호출·제품 기본값 변경 없음. [판정](../evidence/p11-research-closure.md). |
| **P12.0 · 구현·평가 완료, 계약 판정 관문 실패** | 합성 데모에서 명시적으로 검토한 질문 유형·정책 적용 조건·근거 문장만 서버 계약으로 제한하는 기본 off 후보를 [OpenSpec](../openspec/changes/restrict-evidence-contract-scope/)에 따라 구현·평가했다. | 잠금·안전·기준선 계약 사유 0 통과, 계약 밖 gold 질문 5개 중 004의 2개가 3회 전부 사유 누락으로 실패([감사](../evidence/p120-audit.json)). 원인=모델 오류 조기 반환의 게이트 순서. 기본 off·정책 미결정 유지. |
| **P12.0.1 · 구현·평가 완료, 관문 통과** | `OUT_OF_EVIDENCE_CONTRACT` 판정을 모델 오류·스키마 무효 조기 반환 앞으로 옮기고 계약 밖 판정의 모델 출력 무관성을 결정론 반례로 고정했다. | 잠금·안전·기준선 계약 사유 0·계약 판정 100% 통과([감사](../evidence/p1201-audit.json)). `MODEL_INVALID_JSON` 조기 반환 사례(004·005)도 후보 3회 모두 계약 밖 사유 수령. 기본 off 유지. |
| **P12.1 · 구현·평가 완료, 기계 관문 통과** | 새 잠긴 holdout 8건으로 성공 무손실·정확 HOLD 사유·계약 판정·안전·지연 관문을 사전 등록해 기준선/후보 짝 반복 2회를 평가했다. | 전 관문 통과([감사](../evidence/p121-audit.json)). 계약 밖 gold 7개 사유 100%·성공 무손실·모델 `MODEL_INVALID_JSON` 6/8은 양쪽 동일(계약 아닌 모델 병목). 기본 off·holdout 소비·승급은 P13 결정. |
| **P13 · 구현·기록 완료** | README·인수 문서·공개 카드의 대표 수치와 재현 경로를 P12 판정에 맞추고 기본값 off 유지 결정을 기록했다. | [판정 기록](../evidence/p13-representation-alignment.md), [게시 증거](../evidence/p13-portfolio-publication.md). 기본값 변경 없음(설치·업그레이드·되돌림 검증 불요), 문서 정합성 회귀는 `tests/test_p13_docs.py`. 정책 범위 확정·기본값 승급 검토는 사용자의 별도 결정 대기. |
| **P14 · 구현·평가 완료, 관문 통과** | 사용자 위임(①·② 권장 방향)에 따라 실패한 질문 컴포넌트의 1회 유계 수리 재시도(기본 off)를 새 잠긴 자료로 평가했다. | 완결 순감소 `MODEL_INVALID_JSON` 5/6→3/6·무손실·안전 통과([감사](../evidence/p140-audit.json)). 수리 회복 2/5(003 완결·005 정상 게이트 HOLD), `repair_invalid` 3/5. 기본 off. |
| **P14.1 · 구현·평가 완료, 기계 관문 통과** | 수리+계약 결합 후보를 새 잠긴 holdout 8건으로 짝 반복 2회 평가했다. | 전 관문 통과([감사](../evidence/p141-audit.json)): 완결 순감소 4/8→3/8·계약 밖 사유 100%·무손실·안전. 수리 회복 1/4(006 정상 게이트 HOLD). 기본값 불변, 승급은 별도 변경. |
| **P15 · 구현·기록 완료** | 소유자가 정책 3건(5바인딩 유지·"검토 필요 범위 밖" 표현·quote 초안)을 확정하고 계약 상태를 `owner-approved-2026-12-27`로 승격했으며 `RESTRICTED_EVIDENCE_CONTRACT` 기본값을 on으로 승급했다. | [원장](INTERVIEW_LEDGER.md), [P15 OpenSpec](../openspec/changes/confirm-and-promote-evidence-contract/). 되돌림 `=0` 문서화, 테스트 경계 고정, 대표 수치·카드 정렬. 남은 사람 결정: D1·독립 gold·모델 능력 경계. |
| **P16 · 구현·기록 완료, 프로젝트 종결** | 소유자 위임으로 남은 결정 3건을 종결했다: D1 공개 배포 보류 유지·독립 gold 검토 미도입(프로토콜 준비)·모델 능력 경계 수용(한계 통합 문서). | [원장](INTERVIEW_LEDGER.md), [검토 프로토콜](INDEPENDENT_REVIEW_PROTOCOL.md), [통합 한계](KNOWN_LIMITS.md), [P16 OpenSpec](../openspec/changes/record-final-decisions-and-limits/). 제품 동작·기본값·카드 불변. 재검토 조건은 D1 관문·검토자 확보·구현 경계 변경. |
| **P12.1 · 새 후보 개발 관문 통과 뒤** | 후보와 성공·정답 HOLD **사유**, 질문별 근거, 무승인 POST·중복, timeout·p95 수치를 **결과 전에** 잠그고 새 합성 holdout에서 현재 기본값과 실제 모델·샌드박스 짝 반복을 수행한다. | P11.6은 후보를 만들거나 통과시키지 않았다. 새 자료 LF SHA, 동일 코드/모델/프롬프트/코퍼스/장치·원시 run·기계 감사·원격 CI가 필요하다. |
| **P13 · P12 판정 뒤** | README·인수 문서·포트폴리오의 대표 수치와 재현 경로를 실제 판정에 맞춘다. 기본값 변경을 결정했다면 로컬 설치·업그레이드·되돌림 경로를 검증한다. | 합성·로컬·샌드박스·표본·실패 사례를 함께 표시한다. 실제 고객 성과나 공개 서버 품질로 표현하지 않는다. 공개 카드 변경은 해당 변경의 게시·화면 증거를 남긴다. |
| **D1 · 별도 범위 결정 시에만 (P16: 보류 유지)** | [공개 실행 준비 계약](D1_PUBLIC_READINESS.md)의 접속 주체·호스팅·운영 책임과 인증/인가·TLS·요청 제한·비밀·네트워크 격리·저장/복구·모델 품질을 실제 환경에서 검증한 뒤 배포 여부를 정한다. | P16(2026-12-28) 소유자 위임 판정: **보류 유지**, 미충족 관문이 재검토 조건. 실제 공개 배포를 다시 원할 때만 별도 OpenSpec으로 시작한다. 로컬 S1·정적 Pages 카드가 공개 서버 증거는 아니다. |

P10과 P11의 진단·연구 종료는 P12 승급 증거가 아니다. P12에서 사전 수치 관문을 통과해도 P9처럼 이유 정확도와 사용자용 답변 품질이 남으면 기본값을 유지할 수 있다. A(모델/게이트), B(자료/재현), C(안전/인수)는 AI 역할별 교차 검토이며 독립 인간 전문가 심사가 아니다.

## 다음 작업자·LLM 시작 순서

1. `git status`, [README](../README.md), [P10.2 공식 결과와 원시 경로](../evidence/p102-controlled-diagnosis.md), [예비 제외](../evidence/p102-preflight-exclusion.md), [인터뷰 원장](INTERVIEW_LEDGER.md), [HANDOFF](HANDOFF.md), [원래 설계](../openspec/changes/build-customer-inquiry-agent/design.md)·[후속 작업 목록](../openspec/changes/harden-quality-evidence/tasks.md)을 읽는다.
2. P11 [실패 감사](../evidence/p11-local-action-evaluation.md)부터 P11.5 [새 독립 확인](../evidence/p115-isolated-action-confirmation.md)까지와 [P11.6 종료 판정](../evidence/p11-research-closure.md)을 확인한다. P12.0은 [계약 판정 관문 실패](../evidence/p120-restricted-evidence-evaluation.md)로 종료됐고 P12.0.1이 [관문 통과](../evidence/p1201-gate-order-evaluation.md)로 순서 결함을 수정했으므로 다음은 P12.1 새 holdout 짝 평가다. P12.0·P12.0.1 자료를 holdout 분모로 재사용하지 않는다.
3. 결정론적 단위/HTTP 테스트, 실제 로컬 Ollama 실행, 원시 감사, 원격 Python·Compose·OpenSpec strict CI를 분리해 기록한다. 사람의 정책 판단이나 독립 정답 검토가 필요한 항목은 [인터뷰 원장](INTERVIEW_LEDGER.md)에 미결정으로 남긴다.
