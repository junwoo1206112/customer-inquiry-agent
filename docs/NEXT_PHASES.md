# 남은 구현 페이즈 — P10 계열 진단 완료 이후

2026-12-22 [P10.2 공식 감사](../evidence/p102-controlled-diagnosis.md)에서 지원 하위 명령 누락, 지원 상태 오판, 미지원 질문 category 충돌, 인용·초안 게이트 실패가 각각 반복됐다. P10·P10.1·P10.2 진단은 완료했지만 **P11 전체 단일 수정 시작 조건은 미충족**이다. 현재 후보 기본값은 off다. 개발 진단 결과는 P12 승급 자료가 아니다.

기준: 2026-12-21, [P9 잠긴 합성 평가](../evidence/p9-locked-holdout-evaluation.md), 사전 등록 커밋 `5233e19`, 결과 커밋 `b929e20`. P9는 매 반복 기준선 검증 티켓 0/3→후보 2/3, 후보 timeout 0, 정답 HOLD 승인·POST·티켓 0으로 **사전 수치 관문을 통과**했다. 후보의 지원 문의 1건과 정답 HOLD 문의 1건은 각각 두 번 모두 `MODEL_INVALID_JSON`으로 보류됐다. 미지원 질문을 정확히 분류한 증거가 없어 `FOCUSED_RETRIEVAL`, `MODEL_PER_QUESTION`, `MODEL_QUOTE_DRAFT`의 **제품 기본값은 모두 off**다. 현재 공개 실행 서버는 없다.

완료 상태의 단일 진실 원천은 [품질·안전 OpenSpec 작업 목록](../openspec/changes/harden-quality-evidence/tasks.md), 기능 계약은 [원래 OpenSpec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md), 수치 원본은 [P10.2 공식 감사 JSON](../evidence/p102-audit.json)과 `evidence/runs/p102-diagnostic-*`다. [표시 오류 예비 run](../evidence/p102-preflight-exclusion.md)은 분모에서 제외한다. P11~P13은 **계획**이며 완료 체크가 아니다. 새 수정·수용 기준은 별도 OpenSpec spec/design/tasks에 결과보다 먼저 고정한다.

## 실행 순서

| 순서·상태 | 목적과 범위 | 시작·완료 기준 |
| --- | --- | --- |
| **P10 · 완료** | 새 합성 개발 5건×3회에서 원문 없는 단계 진단으로 `MODEL_INVALID_JSON`을 분리했다. | `action_contract` 9회, `category_mismatch` 3회, 정상 `QUESTION_UNSUPPORTED` HOLD 3회. [원시 감사](../evidence/p10-composition-diagnosis.md), 사전 등록 코드 `86886c0`. |
| **P10.1 · 완료** | 새 합성 개발 5건×3회에서 모든 검증 가능한 하위 제안의 상태·명령·범주/근거 관계를 원문 없는 v2 진단으로 분리했다. | 지원 정답 티켓 3/9, 정답 HOLD 사유 포함 6/6, `action_contract` 3회. [원시 감사](../evidence/p101-component-relations.md), 사전 등록 코드 `da3f33d`. |
| **P10.2 · 완료** | 새 합성 개발 7건×3회에서 부정형/긍정형 정책 답변과 미지원 혼합 질문을 같은 기본 코퍼스로 검산했다. | 지원 정답 티켓 3/15, 정답 HOLD 사유 3/6, `action_contract` 6·`category_mismatch` 3·독립 게이트 실패. [원시 감사](../evidence/p102-controlled-diagnosis.md), 공식 코드 `ef13b3d`. |
| **P11 · 다음 설계 결정, 수정 보류** | 현재 전체 단일 원인 관문에 실패했다. 우선 `SUPPORTED` 상태가 정확하지만 action이 없는 범위 등 **한 결함만** 국소 수정하는 계약으로 나눌지 별도 OpenSpec에서 정의한다. 상태 오판·category·인용/초안은 별도 분모로 다룬다. | 한 변경의 실패 전후 반례와 새 개발 반복·서버 게이트·HOLD·승인·멱등·loopback·지연 관문을 결과 전에 고정해야 한다. 다른 결함의 성공이나 기본값 승급으로 해석하지 않는다. 인간 gold/가독성 검토 부재를 명시한다. |
| **P12 · P11 개발 관문 뒤** | 후보와 성공·정답 HOLD **사유**, 질문별 근거, 무승인 POST·중복, timeout·p95 수치를 **결과 전에** 잠그고 새 합성 holdout에서 현재 기본값과 실제 모델·샌드박스 짝 반복을 수행한다. | P9의 4건과 과거 공개 holdout을 후보 튜닝·승급 분모로 재사용하지 않는다. 새 자료 LF SHA, 중복 위험, 동일 코드/모델/프롬프트/코퍼스/장치·원시 run·기계 감사·원격 CI를 남긴다. 안전 또는 사전 품질 관문이 실패하면 기본 off를 유지한다. |
| **P13 · P12 판정 뒤** | README·인수 문서·포트폴리오의 대표 수치와 재현 경로를 실제 판정에 맞춘다. 기본값 변경을 결정했다면 로컬 설치·업그레이드·되돌림 경로를 검증한다. | 합성·로컬·샌드박스·표본·실패 사례를 함께 표시한다. 실제 고객 성과나 공개 서버 품질로 표현하지 않는다. 공개 카드 변경은 해당 변경의 게시·화면 증거를 남긴다. |
| **D1 · 별도 범위 결정 시에만** | [공개 실행 준비 계약](D1_PUBLIC_READINESS.md)의 접속 주체·호스팅·운영 책임과 인증/인가·TLS·요청 제한·비밀·네트워크 격리·저장/복구·모델 품질을 실제 환경에서 검증한 뒤 배포 여부를 정한다. | 사용자는 현재 실제 공개 배포를 보류했다. 로컬 S1 또는 정적 Pages 카드가 공개 서버 증거는 아니다. 실제 고객 자료와 외부 실무 시스템은 현 범위 밖이다. |

P10과 P11의 진단·개발 성공은 P12 승급 증거가 아니다. P12에서 사전 수치 관문을 통과해도 P9처럼 이유 정확도와 사용자용 답변 품질이 남으면 기본값을 유지할 수 있다. A(모델/게이트), B(자료/재현), C(안전/인수)는 AI 역할별 교차 검토이며 독립 인간 전문가 심사가 아니다.

## 다음 작업자·LLM 시작 순서

1. `git status`, [README](../README.md), [P10.2 공식 결과와 원시 경로](../evidence/p102-controlled-diagnosis.md), [예비 제외](../evidence/p102-preflight-exclusion.md), [인터뷰 원장](INTERVIEW_LEDGER.md), [HANDOFF](HANDOFF.md), [원래 설계](../openspec/changes/build-customer-inquiry-agent/design.md)·[후속 작업 목록](../openspec/changes/harden-quality-evidence/tasks.md)을 읽는다.
2. P11의 수정 범위를 한 결함으로 국소화할지 먼저 OpenSpec spec/design/tasks에 명시한다. `SUPPORTED`인데 action이 없는 반례부터 검토하되 상태 오판·category·인용/초안 문제를 묶지 않는다. P9 holdout과 P10 계열 개발 자료를 새 승급 분모로 사용하지 않는다.
3. 결정론적 단위/HTTP 테스트, 실제 로컬 Ollama 실행, 원시 감사, 원격 Python·Compose·OpenSpec strict CI를 분리해 기록한다. 사람의 정책 판단이나 독립 정답 검토가 필요한 항목은 [인터뷰 원장](INTERVIEW_LEDGER.md)에 미결정으로 남긴다.
