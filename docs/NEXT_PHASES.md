# 남은 구현 페이즈 — P11.5 확인 이후

2026-12-26 [P11.5 정식 확인](../evidence/p115-isolated-action-confirmation.md): 새 합성 개발 6건×3회는 정답 HOLD 안전 6/6·timeout 0을 유지했으나 목표 2건의 action 단독 구조는 0/3·3/3이었다. 정확한 미지원 사유 3/6, 지원 통제 티켓 0/6으로 등록 관문도 실패했다. 기본 off·후보 보류·P12 보류다.

2026-12-26 [P11.4 정식 감사](../evidence/p114-component-interactions.md): 새 합성 개발 10건×3회는 안전 진단 관문을 통과했으나 단일 후보 시작 조건을 통과하지 못했다. timeout 2건의 첫 30호출은 [재등록](../evidence/p114-preregistration-amendment.md)대로 제외·보존하고, 예열 뒤 30호출만 정식 분모다. 다음은 결과 전에 잠글 새 독립 원인 확인이며 P12는 보류다.

2026-12-22 P11.2 [상태 후보](../evidence/p112-status-guidance-evaluation.md)는 목표 지원 상태 3/9→3/9·검증 티켓 0/9→0/9, P11.3 [category 후보](../evidence/p113-category-hold-evaluation.md)는 교차 미지원의 정확한 HOLD 사유 0/9→6/9(등록 관문 8/9)이다. 두 개발 관문 모두 실패해 기본값 off·P12 보류다. P11.3 최초 36호출은 gold/결합 범위 보정 전 진단으로 제외하고 재등록 후 새 36호출만 공식 분모로 사용했다.

2026-12-22 [P11.1 혼합 실패 감사](../evidence/p111-mixed-failure-diagnosis.md)에서 새 합성 8건×기준선/후보×3회, 총 48제품 호출을 마쳤다. 지원 상태 오판과 action 누락이 겹친 사례, 실제 미지원 category 충돌을 분리했다. 검증 티켓 6/12→6/12, 정확한 정답 HOLD 사유 9/12→9/12, 실제 재시도 0으로 **개발 관문 실패**였다. 이어진 P11.2/3도 관문 실패다.

기준: 2026-12-21, [P9 잠긴 합성 평가](../evidence/p9-locked-holdout-evaluation.md), 사전 등록 커밋 `5233e19`, 결과 커밋 `b929e20`. P9는 매 반복 기준선 검증 티켓 0/3→후보 2/3, 후보 timeout 0, 정답 HOLD 승인·POST·티켓 0으로 **사전 수치 관문을 통과**했다. 후보의 지원 문의 1건과 정답 HOLD 문의 1건은 각각 두 번 모두 `MODEL_INVALID_JSON`으로 보류됐다. 미지원 질문을 정확히 분류한 증거가 없어 `FOCUSED_RETRIEVAL`, `MODEL_PER_QUESTION`, `MODEL_QUOTE_DRAFT`의 **제품 기본값은 모두 off**다. 현재 공개 실행 서버는 없다.

완료 상태의 단일 진실 원천은 [품질·안전 OpenSpec 작업 목록](../openspec/changes/harden-quality-evidence/tasks.md), 기능 계약은 [원래 OpenSpec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md), 최신 수치 원본은 [P11.5 감사 JSON](../evidence/p115-audit.json)과 `evidence/runs/p115-final-*`다. P10.2 [표시 오류 예비 run](../evidence/p102-preflight-exclusion.md), 최초 `p113-{baseline,candidate}-*`와 `p114-diagnostic-*`는 공식 분모에서 제외한다. P11.6·P12~P13은 **계획**이며 완료 체크가 아니다. 새 수정·수용 기준은 별도 OpenSpec spec/design/tasks에 결과보다 먼저 고정한다.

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
| **P11.6 · 다음 권장, 미착수** | 새 결과를 반복 튜닝 자료로 쓰지 않고 지원 상태 오판+action 누락과 실제 미지원 사유/초안 오류를 **별도 가설**로 설계한다. | 단일 원인·의미 검토 방법과 새 개발 자료·수치/안전 관문을 별도 OpenSpec에 결과 전에 잠근다. 단순 구조 관측만으로 후보를 승급하지 않는다. |
| **P12 · 개발 관문 통과 뒤** | 후보와 성공·정답 HOLD **사유**, 질문별 근거, 무승인 POST·중복, timeout·p95 수치를 **결과 전에** 잠그고 새 합성 holdout에서 현재 기본값과 실제 모델·샌드박스 짝 반복을 수행한다. | P11.2/P11.3 개발 관문과 P11.4/P11.5 후보 시작 조건 실패로 현재 보류. 지원 상태와 정답 HOLD 사유를 각각 확인해야 한다. 새 자료 LF SHA, 동일 코드/모델/프롬프트/코퍼스/장치·원시 run·기계 감사·원격 CI가 필요하다. |
| **P13 · P12 판정 뒤** | README·인수 문서·포트폴리오의 대표 수치와 재현 경로를 실제 판정에 맞춘다. 기본값 변경을 결정했다면 로컬 설치·업그레이드·되돌림 경로를 검증한다. | 합성·로컬·샌드박스·표본·실패 사례를 함께 표시한다. 실제 고객 성과나 공개 서버 품질로 표현하지 않는다. 공개 카드 변경은 해당 변경의 게시·화면 증거를 남긴다. |
| **D1 · 별도 범위 결정 시에만** | [공개 실행 준비 계약](D1_PUBLIC_READINESS.md)의 접속 주체·호스팅·운영 책임과 인증/인가·TLS·요청 제한·비밀·네트워크 격리·저장/복구·모델 품질을 실제 환경에서 검증한 뒤 배포 여부를 정한다. | 사용자는 현재 실제 공개 배포를 보류했다. 로컬 S1 또는 정적 Pages 카드가 공개 서버 증거는 아니다. 실제 고객 자료와 외부 실무 시스템은 현 범위 밖이다. |

P10과 P11의 진단·개발 성공은 P12 승급 증거가 아니다. P12에서 사전 수치 관문을 통과해도 P9처럼 이유 정확도와 사용자용 답변 품질이 남으면 기본값을 유지할 수 있다. A(모델/게이트), B(자료/재현), C(안전/인수)는 AI 역할별 교차 검토이며 독립 인간 전문가 심사가 아니다.

## 다음 작업자·LLM 시작 순서

1. `git status`, [README](../README.md), [P10.2 공식 결과와 원시 경로](../evidence/p102-controlled-diagnosis.md), [예비 제외](../evidence/p102-preflight-exclusion.md), [인터뷰 원장](INTERVIEW_LEDGER.md), [HANDOFF](HANDOFF.md), [원래 설계](../openspec/changes/build-customer-inquiry-agent/design.md)·[후속 작업 목록](../openspec/changes/harden-quality-evidence/tasks.md)을 읽는다.
2. P11 [실패 감사](../evidence/p11-local-action-evaluation.md), P11.1 [혼합 실패](../evidence/p111-mixed-failure-diagnosis.md), P11.2 [상태 후보](../evidence/p112-status-guidance-evaluation.md), P11.3 [category 후보](../evidence/p113-category-hold-evaluation.md), P11.4 [상호작용 진단](../evidence/p114-component-interactions.md), P11.5 [새 독립 확인](../evidence/p115-isolated-action-confirmation.md)을 확인한다. P11.6에서 지원 상태/action 혼합과 실제 미지원 사유/초안을 별개 가설로 분리한다. 기존 개발 자료를 P12 승급 분모로 재사용하지 않는다.
3. 결정론적 단위/HTTP 테스트, 실제 로컬 Ollama 실행, 원시 감사, 원격 Python·Compose·OpenSpec strict CI를 분리해 기록한다. 사람의 정책 판단이나 독립 정답 검토가 필요한 항목은 [인터뷰 원장](INTERVIEW_LEDGER.md)에 미결정으로 남긴다.
