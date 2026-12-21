# 남은 구현 페이즈 — P8.6 진단 이후

기준: 2026-12-21, P8.6 진단 코드 커밋 6adc9da7ce295e301cca04f60cbeed41de935772. 이 문서는 다음 작업자·LLM의 실행 순서다. 완료 체크의 단일 상태 원천은 [품질·안전 OpenSpec tasks](../openspec/changes/harden-quality-evidence/tasks.md)와 [P8.6 tasks](../openspec/changes/diagnose-gate-counterfactuals/tasks.md), 수치의 원본은 [P8.4](../evidence/p84-server-boundary-diagnosis.md)·[P8.5](../evidence/p85-gate-separation-diagnosis.md)·[P8.6](../evidence/p86-gate-counterfactual-diagnosis.md)의 원시 run/감사다. [코드 CI](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50813129971)는 Python·Compose 로컬 노출·OpenSpec strict 성공이며 실제 Ollama 평가는 로컬에서 수행했다.

## 현재 판정

- P8.1~P8.6 개발 진단, S1 제한 로컬 신뢰 경계, D1 공개용 계약·준비 검토는 완료했다. D1의 실제 공개 서버 배포는 사용자가 보류했다.
- [P8.2 잠긴 합성 개발 5건×3회](../evidence/p82-repeated-product-diagnosis.md): chat read timeout 9/15, 응답 후 게이트 HOLD 6/15, 기대 티켓 0/12, 인증 POST·티켓 0.
- [P8.3 선택 개발 5호출](../evidence/p83-product-boundary-diagnosis.md): 헤더 전 read timeout 2, 응답 후 게이트 HOLD 3, 승인·POST·티켓 0. dev-022는 P8.2의 timeout 3/3과 달리 이번에는 응답 후 스키마 HOLD였다. 이 두 실험은 서로 다른 실행 조건/반복 수의 개발 진단이며 품질 추세가 아니다.
- [P8.4 잠긴 개발 3건×3회](../evidence/p84-server-boundary-diagnosis.md): 헤더 전 read timeout 6/9, 응답 후 스키마 HOLD 3/9. Gin 완료 행은 각 시간창에 1개였으나 요청 ID·응답 시작·모델 내부 단계가 없어 시간상 연계까지만 가능하다. 캐시/외부 부하는 미계측이다.
- [P8.5 잠긴 개발 2건×3회](../evidence/p85-gate-separation-diagnosis.md): 응답 후 무효 인용·초안 불일치 HOLD 각 6/6, 모델 티켓 명령 존재 6/6. dev-021은 gold 2/2, dev-023은 gold 1/2 노출이다. 두 실험의 승인·POST·티켓은 모두 0이다.
- [P8.6 개발 2건×3회](../evidence/p86-gate-counterfactual-diagnosis.md): 원래 HOLD 6/6, 단독 통제는 각각 다른 HOLD가 남고 조합만 **가상 게이트 PASS** 6/6이다. dev-023 두 번째 질문의 정답 근거 일치는 0이다. 승인·POST·티켓 0. 중립 초안은 답변이 아니므로 P9 성공 증거가 아니다.
- timeout 내부 위치와 두 사례의 단일 개선 대상은 미확정이다. P9 후보·새 승급 holdout·기본값 변경은 [보류](../evidence/p9-candidate-decision.md)한다. 빠른 HOLD나 검색 노출은 티켓 성공이 아니다.

## 남은 페이즈

| 순서 | 페이즈 | 할 일 | 완료 증거·진행 조건 |
|---|---|---|---|
| 완료 | **P8.4 서버 경계 판별** | 기존 Gin 완료 로그의 허용 필드와 제품 단일 호출 9건을 시간창으로 대조했다. | [원시·한계](../evidence/p84-server-boundary-diagnosis.md): 9/9 조건부 시간 일치. 요청 ID·첫 바이트·내부 단계 미관측으로 timeout 원인 판정은 보류. |
| 완료 | **P8.5 검색·게이트 실패 분리** | 합성 게이트 반례와 실제 모델 6호출을 분리하고 검색 gold·모델 인용·초안·명령을 검산했다. | [원시·한계](../evidence/p85-gate-separation-diagnosis.md): 두 사례 모두 인용·초안 HOLD가 반복, 명령 존재 6/6, 승인/POST/티켓 0. 단일 원인 미확정. |
| 완료 | **P8.6 게이트 반사실 진단** | 동일 실제 제품 제안을 메모리에서 인용 제거·중립 초안·조합으로 재검산하고 원래 안전 분모와 분리했다. | [원시·한계](../evidence/p86-gate-counterfactual-diagnosis.md): 단독 통제 HOLD, 조합 가상 PASS 6/6. dev-023 질문 gold 누락·실답변 품질 미검증으로 단일 후보 미확정. |
| 원인별 추가 판별 뒤 | **P9 단일 후보 평가** — 보류 | 다음 개발 실험에서 확인된 한 개선 대상에 후보 한 가지만 정한다. 새 합성 holdout의 질문별 정답·중복 위험·LF SHA와 성공/안전/지연 수치 게이트를 결과 전에 고정한다. 같은 조건의 기준선/후보 짝·반복 실측 후 기본값을 결정한다. | 새 OpenSpec 사전 등록, 모델 digest·코드/프롬프트/코퍼스·자료 SHA가 있는 원시 run, 성공 전이·정답 HOLD·승인/POST/중복·timeout/p95 검산, CI. 실패·원인 미확정이면 기본 off/보류. |
| 별도 사용자 범위 결정 뒤 | **D1 공개 실행 서버** — 배포 보류 | [준비 검토](D1_PUBLIC_READINESS.md)의 접속 주체·호스팅·보존/운영 책임을 정하고 인증/인가·TLS·요청 제한·비밀·격리·백업/복구·품질 수용 수치를 설계/검증한다. | 공개용 OpenSpec·실제 환경 HTTP/운영/복구 결과·배포/롤백·URL 확인. 현재의 S1 로컬 모드나 GitHub Pages 카드는 공개 실행 증거가 아니다. 실고객 자료·외부 실무 시스템은 현 범위 밖이다. |

다음 품질 실험은 내부 서버 단계 또는 모델의 무효 인용·초안 실패 중 **한 가설**을 사전 고정하고 개발 자료에서 통제 검증해야 한다. 현재 Gin 로그는 내부 단계 계측을 제공하지 않으며, 한 게이트 사유를 고쳐도 다른 HOLD 사유가 남을 수 있다. 재현 가능한 단일 개선 대상이 확인되면 그 대상에 한정한 P9를 설계한다. P7 등 과거 공개 holdout은 후보 진단 참고만 하며 P9 승급 자료로 재사용하지 않는다.

## 다음 작업자·LLM 시작 순서

1. Git 상태와 [README](../README.md), [원래 기능 spec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md)·[설계](../openspec/changes/build-customer-inquiry-agent/design.md), [인터뷰 원장](INTERVIEW_LEDGER.md), [P8.4](../evidence/p84-server-boundary-diagnosis.md)·[P8.5](../evidence/p85-gate-separation-diagnosis.md) 원시 증거, [P9 보류 판정](../evidence/p9-candidate-decision.md), [S1 경계](../evidence/s1-local-trust-boundary.md), [D1 준비 상태](D1_PUBLIC_READINESS.md)를 읽는다.
2. 다음 원인별 개발 실험의 **한 가설**·관측 필드·중단 조건을 새 OpenSpec spec/design/tasks에 코드보다 먼저 고정하고 [HANDOFF](HANDOFF.md)에 이유·영향을 적는다. A(모델/게이트), B(자료/재현), C(안전/인수)는 AI 교차 검토 관점이며 독립 인간 심사가 아니다.
3. 합성 개발 자료만 사용하고 모델·코드·프롬프트·코퍼스·자료 SHA와 실행 순서/반복 수를 manifest에 남긴다. 프롬프트·모델 원문·비밀을 진단 메타데이터나 서버 로그로 Git에 넣지 않는다. 승인/권한/멱등/HOLD/loopback 샌드박스 경계를 검산한다.
4. 결정론적/HTTP 테스트, 실제 로컬 Ollama run, 원시 감사, 원격 Python·OpenSpec strict CI를 구분한다. P9 시작 조건이 충족되지 않으면 관측된 한계와 다음 판별 가설을 기록하고 보류를 유지한다.

실제 고객 정책, 독립 인간 정답 검토, 공개 서버 접속 대상/운영 범위는 미결정이다. 사람이 결정해야 할 항목은 [인터뷰 원장](INTERVIEW_LEDGER.md)에 남기며 AI 역할 검토를 사람 승인으로 바꾸지 않는다.
