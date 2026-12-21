# 남은 구현 페이즈 — P8.1 완료 뒤 인수 계획

**현재 갱신 (2026-12-21):** [P8.1 계측](../openspec/changes/instrument-local-model-phases/)과 [실제 모델 단회 관측](../evidence/p81-nonstream-phase-diagnostics.md)을 완료했다. 합성 개발 3호출 중 chat read timeout 2, 응답 후 게이트 HOLD 1, 티켓·인증 POST 0이었다. 제품 내부 생성 원인은 미확정이다. 다음 권장 단계는 **P8.2 새 개발 사례 잠금·최소 3회 반복·원인 판정**이다. 아래 초기 상태·절차의 P8.1 ‘미착수’ 문장은 계획 당시 기록이다.

기준: 2026-12-20, 계획 직전 커밋 `9c15f24e7e7b92103f63c3430e771eac38b44e1c`. 이 문서는 **착수 순서와 완료 기준**이다. 실제 체크박스의 단일 상태 원천은 [품질·안전 OpenSpec tasks](../openspec/changes/harden-quality-evidence/tasks.md)이며, 완료 수치의 원본은 [P8 진단](../evidence/p8-multi-question-diagnosis.md)과 각 `evidence/` run이다. 계획의 미착수 항목을 구현 완료로 표시하지 않는다.

## 현재 확인된 상태

- [F0/F1 정적 포트폴리오 게시·재생 검증](../evidence/f1-portfolio-publication.md)과 [P8 복수 질문 개발 진단](../openspec/changes/diagnose-multi-question-failures/tasks.md)은 완료됐다. 최근 [프로젝트 CI](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50693472075)의 Python 테스트·Compose 노출 검사·OpenSpec strict는 성공했다. CI는 실제 Ollama 평가를 대신하지 않는다.
- P8 합성 개발 사례 3건×2회의 제품 경로에서는 검색 정답 근거가 매회 5/5 노출됐지만 `MODEL_TIMEOUT` 4/6, 응답 후 게이트 HOLD 2/6, 기대 티켓 0/4였다. 별도 스트리밍 6호출에서는 4건이 25초 동안 첫 이벤트가 없었다. 비스트리밍 타임아웃의 내부 단계와 단일 개선 원인은 아직 미확정이다.
- P5 검색·P6 출력·P7 25초 대기 후보는 모두 기본 off다. 공개 P7 holdout의 1/16·복수 질문 0/4와 P8 개발 0/4는 **다른 자료·목적**의 수치이며 추세가 아니다. 실고객 자료·실무 시스템·공개 실행 서버는 현재 범위 밖이다.

## 의존 순서와 종료 관문

| 페이즈 | 시작 조건·상태 | 구현 범위 | 완료 증거·중단 조건 |
|---|---|---|---|
| **P8.1 제품 호출 단계 계측** — 완료 | `stream:false`의 digest/chat/parse 경계와 timeout 작업 종류를 기본 off로 계측. 실제 단회에서 chat read timeout 2/3. **내부 생성 원인은 미확정** | [OpenSpec](../openspec/changes/instrument-local-model-phases/), [원시 run·검산](../evidence/p81-nonstream-phase-diagnostics.md), 코드 `1f32ff2`·원격 CI |
| **P8.2 개발 반복·원인 판정** — 다음 권장 | 계측 계약·테스트 완료. **미착수** | 기존 P8 3건에 새 합성 복수 질문 개발 사례를 결과 전 잠금. 같은 코드·모델 digest·문서·seed에서 각 사례 최소 3회 제품 실행. 순서·모델 온도/캐시·부하·단계/게이트/검색/티켓을 원시 행으로 검산하고 A/B/C 검토 | 개발 manifest/SHA, 원시 run·반복 분모·안전 감사·CI·판정. 내부 원인이 혼재하거나 미확정이면 P9 후보를 보류하고 다음 판별 실험 기록 |
| **P9 단일 후보·새 잠긴 평가** — 조건 충족 뒤 | P8.2가 **한 개선 대상**을 근거로 확인할 때만. 현재 **보류** | 별도 OpenSpec에서 후보 1종·기본 off·전체/복수 질문 성공·정답 HOLD·승인/POST/중복·타임아웃·지연의 수치 게이트를 결과 전에 확정. 새 독립 합성 holdout의 질문별 정답·SHA를 잠그고 동일 조건의 실제 모델 기준선/후보 짝·반복 평가 | 사전 등록 시각/해시, 독립 인간 주석 여부, 동일 commit/digest·원시 run·비교 JSON·분모·안전 검산·CI. 게이트 하나라도 미달하면 기본 off. 기존 공개 holdout 재사용 금지 |
| **S1 로컬 신뢰 경계 보강** — 조건부 | 신뢰하는 단일 호스트 외 사용 또는 더 넓은 보안 주장이 필요할 때만. **미착수** | 자기 선언 `synthetic=true`, 불완전 PII 패턴, 인증 없는 조회, 샌드박스 직접 POST·기본 토큰을 별도 위협 모델·OpenSpec으로 다룸 | 합성 실패 전후 HTTP 반례, 인증/직접 POST·승인/HOLD/멱등 회귀, 남은 공격 경로·CI. 실제 개인정보 입력 허가나 D1 승인 아님 |
| **D1 공개 실행 서버** — 별도 결정 | 사용자가 정적 사이트와 다른 실제 실행 서버를 명시적으로 원하고 S1 등 보안 선행 조건이 충족될 때만. **범위 미결정** | 인증·인가·비밀·rate limit·TLS/네트워크·영속성/복구·모델 품질 기준을 새 OpenSpec과 위협 모델로 설계·검증 | 범위 결정, HTTP/운영 검증, 배포·되돌림 기록. Pages·로컬 Compose·P8/P9 결과를 공개 배포 증거로 대체 금지 |

P8.1→P8.2→P9가 **로컬 품질 경로**다. S1은 사용 환경 확대에 따른 별도 경로이며 D1은 새로운 공개 실행 범위 결정이 있어야 시작한다. P8.1/2의 진단 완료는 P9 후보의 성공이나 기본값 승급을 뜻하지 않는다.

## 다음 작업자·LLM 인수 순서

1. `git status --short`로 작업 상태를 확인하고 [README](../README.md), [인터뷰 원장](INTERVIEW_LEDGER.md), [P8 원시 증거](../evidence/p8-multi-question-diagnosis.md), [P8.1 실측 증거](../evidence/p81-nonstream-phase-diagnostics.md), [P8.1 OpenSpec](../openspec/changes/instrument-local-model-phases/), [남은 체크박스](../openspec/changes/harden-quality-evidence/tasks.md)를 읽는다. 기능·구조 계약은 [원래 spec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md)과 [design](../openspec/changes/build-customer-inquiry-agent/design.md)이다.
2. P8.2 새 개발 사례·반복 조건·원인 판정/보류 기준을 별도 OpenSpec spec/design/tasks에 **코드와 실제 결과보다 먼저** 고정하고 [HANDOFF](HANDOFF.md)에 이유·영향을 기록한다. 제품 승인·권한·멱등·HOLD·loopback 경계를 유지한다. 모델·검색 문서를 HTTP 명령으로 사용하지 않는다.
3. P8.2의 새 자료는 개발용으로 잠그고 기존 P7 공개 holdout을 후보 선택에 쓰지 않는다. 실제 모델 run의 코드 SHA·모델 digest·프롬프트/코퍼스·자료 SHA·장치·반복 수·시간을 보존한다. 분모·중첩 HOLD·승인/POST/DB 티켓을 검산한다.
4. P9는 P8.2의 단일 원인 판정이 있을 때만 별도 변경으로 착수한다. 후보·새 holdout·수치 게이트를 모델 결과 전에 고정한다. S1/D1은 각각의 시작 조건이 충족될 때만 범위를 새로 결정한다. 체크박스는 재현 명령·결과·원격 CI가 있을 때만 닫는다.

A(모델·게이트), B(자료·재현), C(안전·인수)는 AI 교차 검토 관점이며 독립 인간 전문가 심사가 아니다. 사람 판단이 필요한 실제 정책·공개 실행 범위·독립 정답 검토는 [인터뷰 원장](INTERVIEW_LEDGER.md)에 미결정으로 둔다.
