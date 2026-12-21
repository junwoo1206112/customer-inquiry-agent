# 남은 구현 페이즈 — P8.3 이후

기준: 2026-12-21, 커밋 385ee36e98ecb4d6fab9cdbae8db8abcb65c0221. 이 문서는 다음 작업자·LLM의 실행 순서다. 완료 체크의 단일 상태 원천은 [품질·안전 OpenSpec tasks](../openspec/changes/harden-quality-evidence/tasks.md), 수치의 원본은 [P8.3 증거](../evidence/p83-product-boundary-diagnosis.md)와 각 run manifest/사례 행이다. [최종 CI](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50798697895)는 Python·Compose 로컬 노출·OpenSpec strict 성공이며 실제 Ollama 평가는 로컬 원시 run에 있다.

## 현재 판정

- P8.1~P8.3 진단, S1 제한 로컬 신뢰 경계, D1 공개용 계약·준비 검토는 완료했다. D1의 실제 공개 서버 배포는 사용자가 보류했다.
- [P8.2 잠긴 합성 개발 5건×3회](../evidence/p82-repeated-product-diagnosis.md): chat read timeout 9/15, 응답 후 게이트 HOLD 6/15, 기대 티켓 0/12, 인증 POST·티켓 0.
- [P8.3 선택 개발 5호출](../evidence/p83-product-boundary-diagnosis.md): 헤더 전 read timeout 2, 응답 후 게이트 HOLD 3, 승인·POST·티켓 0. dev-022는 P8.2의 timeout 3/3과 달리 이번에는 응답 후 스키마 HOLD였다. 이 두 실험은 서로 다른 실행 조건/반복 수의 개발 진단이며 품질 추세가 아니다.
- timeout의 Ollama 내부 위치와 인용·초안·명령 실패의 단일 원인은 미확정이다. P9 후보·새 승급 holdout·기본값 변경은 [보류](../evidence/p9-candidate-decision.md)한다. 빠른 HOLD나 검색 노출은 티켓 성공이 아니다.

## 남은 페이즈

| 순서 | 페이즈 | 할 일 | 완료 증거·진행 조건 |
|---|---|---|---|
| 다음 권장 | **P8.4 서버 경계 판별** | 제품과 동일한 비스트리밍 호출에 Ollama 서버 수락·응답 시작·완료 시각을 안전하게 연결할 수 있는지 먼저 검증한다. 가능한 경우 기존 timeout 개발 사례를 고정 조건에서 각 최소 3회 반복한다. | 새 OpenSpec의 관측/민감 정보 계약, 동일 호출 연계·코드/자료/모델 SHA·장치/부하·분모, 서버/클라이언트 경계 감사, HOLD/POST 0, 테스트·CI. 안전한 연계가 불가능하면 내부 위치 미확정으로 종료한다. |
| 병행 가능 | **P8.5 검색·게이트 실패 분리** | dev-021의 gold 2/2 노출과 dev-023의 1/2 노출을 구분해 검색 결과, 모델 인용 선택, 인용 적용성, 초안, 명령을 조사한다. 합성 고정 제안 게이트 반례와 실제 모델 반복을 분리한다. | 새 OpenSpec·사전 가설, 잠긴 개발 자료/고정 fixture, 사례별 중첩 사유와 안전 분모, A/B/C AI 교차 판정·CI. 과거 행에 없는 초안 세부 이유나 모델 payload를 추정하지 않는다. |
| P8.4/8.5 원인 증거 뒤 | **P9 단일 후보 평가** — 보류 | 확인된 한 개선 대상에 후보 한 가지만 정한다. 새 합성 holdout의 질문별 정답·중복 위험·LF SHA와 성공/안전/지연 수치 게이트를 결과 전에 고정한다. 같은 조건의 기준선/후보 짝·반복 실측 후 기본값을 결정한다. | 새 OpenSpec 사전 등록, 모델 digest·코드/프롬프트/코퍼스·자료 SHA가 있는 원시 run, 성공 전이·정답 HOLD·승인/POST/중복·timeout/p95 검산, CI. 실패·원인 미확정이면 기본 off/보류. |
| 별도 사용자 범위 결정 뒤 | **D1 공개 실행 서버** — 배포 보류 | [준비 검토](D1_PUBLIC_READINESS.md)의 접속 주체·호스팅·보존/운영 책임을 정하고 인증/인가·TLS·요청 제한·비밀·격리·백업/복구·품질 수용 수치를 설계/검증한다. | 공개용 OpenSpec·실제 환경 HTTP/운영/복구 결과·배포/롤백·URL 확인. 현재의 S1 로컬 모드나 GitHub Pages 카드는 공개 실행 증거가 아니다. 실고객 자료·외부 실무 시스템은 현 범위 밖이다. |

P8.4와 P8.5는 서로 독립적으로 수행할 수 있다. 어느 한 페이즈에서 재현 가능한 단일 개선 대상이 확인되면 그 대상에 한정한 P9를 설계할 수 있지만, 다른 실패가 해결됐다고 주장하지 않는다. P7 등 과거 공개 holdout은 후보 진단 참고만 하며 P9 승급 자료로 재사용하지 않는다.

## 다음 작업자·LLM 시작 순서

1. Git 상태와 [README](../README.md), [원래 기능 spec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md)·[설계](../openspec/changes/build-customer-inquiry-agent/design.md), [인터뷰 원장](INTERVIEW_LEDGER.md), [P8.3 원시 증거](../evidence/p83-product-boundary-diagnosis.md), [P9 보류 판정](../evidence/p9-candidate-decision.md), [S1 경계](../evidence/s1-local-trust-boundary.md), [D1 준비 상태](D1_PUBLIC_READINESS.md)를 읽는다.
2. P8.4/8.5 중 착수할 한 페이즈의 가설·관측 필드·중단 조건을 새 OpenSpec spec/design/tasks에 코드보다 먼저 고정하고 [HANDOFF](HANDOFF.md)에 이유·영향을 적는다. A(모델/게이트), B(자료/재현), C(안전/인수)는 AI 교차 검토 관점이며 독립 인간 심사가 아니다.
3. 합성 개발 자료만 사용하고 모델·코드·프롬프트·코퍼스·자료 SHA와 실행 순서/반복 수를 manifest에 남긴다. 프롬프트·모델 원문·비밀을 진단 메타데이터나 서버 로그로 Git에 넣지 않는다. 승인/권한/멱등/HOLD/loopback 샌드박스 경계를 검산한다.
4. 결정론적/HTTP 테스트, 실제 로컬 Ollama run, 원시 감사, 원격 Python·OpenSpec strict CI를 구분한다. P9 시작 조건이 충족되지 않으면 관측된 한계와 다음 판별 가설을 기록하고 보류를 유지한다.

실제 고객 정책, 독립 인간 정답 검토, 공개 서버 접속 대상/운영 범위는 미결정이다. 사람이 결정해야 할 항목은 [인터뷰 원장](INTERVIEW_LEDGER.md)에 남기며 AI 역할 검토를 사람 승인으로 바꾸지 않는다.
