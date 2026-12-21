# 남은 구현 페이즈 — P8.2 진단 뒤 인수 계획

**P8.3 결과 (2026-12-21):** [제품 HTTP 경계 진단](../evidence/p83-product-boundary-diagnosis.md)에서 새 선택 개발 5호출 중 헤더 미관측 read timeout 2, 헤더·본문 완료 뒤 게이트 HOLD 3을 관측했다. `dev-022`는 이전 timeout과 다른 실패 경로였다. 단일 원인이 여전히 미확정이라 P9는 보류한다. 다음 판별 작업은 민감 정보 없이 Ollama 서버 수락·완료를 동일 제품 호출과 연결할 수 있는지 설계·검증하는 것이다. D1 실제 배포는 보류한다.

**P8.3 진행 (2026-12-21):** [제품 HTTP 경계·검색/게이트 분리 OpenSpec](../openspec/changes/discriminate-product-http-and-gates/)을 먼저 고정했다. 기본 off 계측·합성 계약·실제 로컬 개발 호출의 검산 뒤 P9 보류 여부를 다시 판정한다. 헤더 전후 구분만으로 Ollama 내부 처리 원인을 확정하지 않는다.

**현재 갱신 (2026-12-21):** [P8.2 제품 5건×3회](../evidence/p82-repeated-product-diagnosis.md)에서 chat read timeout 9/15, 응답 후 게이트 실패 6/15와 새 사례의 검색 근거 누락이 함께 재현됐다. 단일 내부 원인이 미확정이라 [P9 후보는 보류](../evidence/p9-candidate-decision.md)한다. S1은 [제한 로컬 모드](../evidence/s1-local-trust-boundary.md)를 구현했다. D1은 사용자 결정에 따라 [공개용 계약·준비 검토](D1_PUBLIC_READINESS.md)까지만 진행하고 실제 배포는 보류한다. 아래 이전 ‘P8.2 미착수’ 문장은 초기 계획 당시 기록이다.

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
| **P8.2 개발 반복·원인 판정** — 완료 | 5건×3회, 동일 코드/모델/자료 SHA, 순차 실행 | [원시·감사](../evidence/p82-repeated-product-diagnosis.md): timeout 9/15·응답 후 게이트 실패 6/15·티켓/POST 0. 단일 원인 미확정 |
| **P9 단일 후보·새 잠긴 평가** — 보류 | P8.2에서 여러 독립 실패와 내부 위치 미확정 | [보류 판정](../evidence/p9-candidate-decision.md). 먼저 모델 서버 처리/전송과 검색·인용/초안/명령을 분리한 개발 증거 확보. 그 뒤 후보·새 holdout·수치 게이트 사전 등록 |
| **S1 로컬 신뢰 경계 보강** — 제한 모드 구현 | `LOCAL_TRUST_MODE=restricted`의 비공개 비밀·서버 인증·UI CSRF·서명 POST | [S1 HTTP/위협 증거](../evidence/s1-local-trust-boundary.md). 동일 호스트 비밀 탈취·실제 개인정보·공개 다중 사용자 권한은 남음 |
| **D1 공개 실행 서버** — 계약·검증만 | 사용자가 이번에는 실제 배포를 보류. 접속 대상/호스트/운영 책임 미결정 | [공개용 계약·미충족 관문](D1_PUBLIC_READINESS.md). 공개 HTTP·백업/복구·품질 수용/배포 증거 없음. 외부 바인딩 금지 유지 |

P8.1→P8.2→P9가 **로컬 품질 경로**다. S1은 사용 환경 확대에 따른 별도 경로이며 D1은 새로운 공개 실행 범위 결정이 있어야 시작한다. P8.1/2의 진단 완료는 P9 후보의 성공이나 기본값 승급을 뜻하지 않는다.

## 다음 작업자·LLM 인수 순서

1. `git status --short`로 작업 상태를 확인하고 [README](../README.md), [인터뷰 원장](INTERVIEW_LEDGER.md), [P8.2 원시·판정](../evidence/p82-repeated-product-diagnosis.md), [P9 보류 근거](../evidence/p9-candidate-decision.md), [S1](../evidence/s1-local-trust-boundary.md), [D1](D1_PUBLIC_READINESS.md), [남은 체크박스](../openspec/changes/harden-quality-evidence/tasks.md)를 읽는다. 기능·구조 계약은 [원래 spec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md)과 [design](../openspec/changes/build-customer-inquiry-agent/design.md)이다.
2. P9 전 개발 판별 실험에서는 제품과 동일한 입력/옵션에서 모델 서버 처리·전송 지연을 구분하고, 검색·인용/초안/명령 실패를 별도로 재현한다. 새 실험은 별도 OpenSpec/자료·관문을 결과 전에 잠그고 [HANDOFF](HANDOFF.md)에 이유·영향을 기록한다. 제품 승인·권한·멱등·HOLD·loopback 경계를 유지한다.
3. 기존 P7 공개 holdout을 후보 선택에 쓰지 않는다. 새 개발 판별 run에는 코드 SHA·모델 digest·프롬프트/코퍼스·자료 SHA·장치·반복 수·시간을 보존하고 분모·중첩 HOLD·승인/POST/DB 티켓을 검산한다.
4. P9는 단일 원인/개선 대상이 확인될 때만 별도 변경으로 착수한다. 후보·새 holdout·수치 게이트를 모델 결과 전에 고정한다. S1 제한 모드를 공개용 인증으로 사용하지 않으며 D1은 현재 배포 보류다. 체크박스는 재현 명령·결과·원격 CI가 있을 때만 닫는다.

A(모델·게이트), B(자료·재현), C(안전·인수)는 AI 교차 검토 관점이며 독립 인간 전문가 심사가 아니다. 사람 판단이 필요한 실제 정책·공개 실행 범위·독립 정답 검토는 [인터뷰 원장](INTERVIEW_LEDGER.md)에 미결정으로 둔다.
