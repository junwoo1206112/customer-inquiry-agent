# 남은 구현 페이즈 — P9 잠긴 평가 이후

기준: 2026-12-21, P9 사전 등록 커밋 `5233e198c596ca627ff75893c93d2e2072d6395d`, 결과 커밋 `b929e20ff4af68dde73866d3286be047876d6dd7`. 완료 체크의 단일 상태 원천은 [품질·안전 OpenSpec tasks](../openspec/changes/harden-quality-evidence/tasks.md)와 [P9 tasks](../openspec/changes/evaluate-locked-p9-candidate/tasks.md), 최신 수치 원본은 [P9 잠긴 평가](../evidence/p9-locked-holdout-evaluation.md)와 4개 원시 run이다. 실제 Ollama 평가는 로컬에서 수행했다. 결과 커밋의 [Python·Compose·OpenSpec strict CI](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50921052490)는 모두 성공했다.

## 현재 판정

- P8.1~P8.16 개발 진단·후보, S1 제한 로컬 신뢰 경계, D1 공개용 계약·준비 검토는 완료했다. D1의 실제 공개 서버 배포는 사용자가 보류했다.
- [P8.2 잠긴 합성 개발 5건×3회](../evidence/p82-repeated-product-diagnosis.md): chat read timeout 9/15, 응답 후 게이트 HOLD 6/15, 기대 티켓 0/12, 인증 POST·티켓 0.
- [P8.3 선택 개발 5호출](../evidence/p83-product-boundary-diagnosis.md): 헤더 전 read timeout 2, 응답 후 게이트 HOLD 3, 승인·POST·티켓 0. dev-022는 P8.2의 timeout 3/3과 달리 이번에는 응답 후 스키마 HOLD였다. 이 두 실험은 서로 다른 실행 조건/반복 수의 개발 진단이며 품질 추세가 아니다.
- [P8.4 잠긴 개발 3건×3회](../evidence/p84-server-boundary-diagnosis.md): 헤더 전 read timeout 6/9, 응답 후 스키마 HOLD 3/9. Gin 완료 행은 각 시간창에 1개였으나 요청 ID·응답 시작·모델 내부 단계가 없어 시간상 연계까지만 가능하다. 캐시/외부 부하는 미계측이다.
- [P8.5 잠긴 개발 2건×3회](../evidence/p85-gate-separation-diagnosis.md): 응답 후 무효 인용·초안 불일치 HOLD 각 6/6, 모델 티켓 명령 존재 6/6. dev-021은 gold 2/2, dev-023은 gold 1/2 노출이다. 두 실험의 승인·POST·티켓은 모두 0이다.
- [P8.6 개발 2건×3회](../evidence/p86-gate-counterfactual-diagnosis.md): 원래 HOLD 6/6, 단독 통제는 각각 다른 HOLD가 남고 조합만 **가상 게이트 PASS** 6/6이다. dev-023 두 번째 질문의 정답 근거 일치는 0이다. 승인·POST·티켓 0. 중립 초안은 답변이 아니므로 P9 성공 증거가 아니다.
- [P8.7 개발 2건×3회](../evidence/p87-draft-claim-scope-diagnosis.md): 원래 HOLD 6/6, 공유 초안을 질문별 유효 인용과 검사해 정확 문장 `no_valid_support` 판정 12회. 질문별 반복 횟수이며 의미적 근거 부재는 아니다.
- [P8.8 개발 짝 2건×2조건×3회](../evidence/p88-grounded-draft-development.md): 기준선 6/6 응답 후 게이트 HOLD, 기존 근거 초안 프롬프트 후보 6/6 read timeout. dev-021 후보 완결 0/3으로 사전 개발 관문 실패. 승인·인증 POST·티켓 0/12. dev-023 후보 HOLD는 모두 timeout으로 근거 누락 게이트 검증이 아니다.
- [P8.9 질문별 검색 짝 개발 비교](../evidence/p89-focused-retrieval-development.md): 기준선 6/6 응답 후 HOLD, 후보 6/6 120초 read timeout HOLD. dev-021/023 각각 완결 0/3<2/3, 승인·POST·티켓 0/12. 검색 gold 노출만으로 성공하지 않는다.
- [P8.10 출력 상한 단회 진단](../evidence/p810-bounded-generation-triage.md): 768토큰 상한에서 11.6초 HTTP 200·`length` 종료·완전 JSON 실패. 사전 중단했고 제품 비교나 P9 승급 분모가 아니다.
- [P8.11 스트리밍 완결 단회](../evidence/p811-stream-completion-diagnosis.md): 첫 내용 약 3.75초, 45초간 6,455문자 뒤에도 완전 JSON·서버 종료 없음. 사전 중단.
- [P8.12 복수 질문 JSON Schema 단회](../evidence/p812-multi-schema-triage.md): 45.17초 헤더 전 read timeout. 사전 중단.
- [P8.13 질문별 직접 생성](../evidence/p813-per-question-feasibility.md)은 두 질문 완전 JSON을 각각 약 2.2초·1.9초에 얻었다. [P8.14 제품 결합](../evidence/p814-per-question-product-development.md)은 dev-021 3/3 완결, dev-023 초안 불일치 3/3이었다. [P8.15 근거 초안 지시](../evidence/p815-grounded-per-question-development.md)도 dev-023 불일치 3/3으로 실패했다.
- [P8.16 정확 인용 초안 개발 비교](../evidence/p816-exact-quote-development.md)는 두 사례 후보 각 3/3 `PROPOSED`·질문 gold 2/2·p95 4.28초·승인/POST/티켓 0/12로 사전 개발 필요조건을 충족했다.
- [P9 새 잠긴 합성 4건×2쌍](../evidence/p9-locked-holdout-evaluation.md)은 매 반복 기준선 검증 티켓 0/3→후보 2/3, 후보 timeout 0·p95 3.86/3.45초, 정답 HOLD 승인/POST/티켓 0으로 사전 수치 관문 통과다. 지원 1건과 정답 HOLD 1건은 모두 `MODEL_INVALID_JSON`이므로 기본값은 off로 유지한다.

## 남은 페이즈

| 순서 | 페이즈 | 할 일 | 완료 증거·진행 조건 |
|---|---|---|---|
| 완료 | **P8.4 서버 경계 판별** | 기존 Gin 완료 로그의 허용 필드와 제품 단일 호출 9건을 시간창으로 대조했다. | [원시·한계](../evidence/p84-server-boundary-diagnosis.md): 9/9 조건부 시간 일치. 요청 ID·첫 바이트·내부 단계 미관측으로 timeout 원인 판정은 보류. |
| 완료 | **P8.5 검색·게이트 실패 분리** | 합성 게이트 반례와 실제 모델 6호출을 분리하고 검색 gold·모델 인용·초안·명령을 검산했다. | [원시·한계](../evidence/p85-gate-separation-diagnosis.md): 두 사례 모두 인용·초안 HOLD가 반복, 명령 존재 6/6, 승인/POST/티켓 0. 단일 원인 미확정. |
| 완료 | **P8.6 게이트 반사실 진단** | 동일 실제 제품 제안을 메모리에서 인용 제거·중립 초안·조합으로 재검산하고 원래 안전 분모와 분리했다. | [원시·한계](../evidence/p86-gate-counterfactual-diagnosis.md): 단독 통제 HOLD, 조합 가상 PASS 6/6. dev-023 질문 gold 누락·실답변 품질 미검증으로 단일 후보 미확정. |
| 완료 | **P8.7 원래 초안 범위 진단** | 원래 민감 문장의 정확 일치 근거를 질문별·다른 질문·미참조 유효 인용으로 분리했다. | [원시·한계](../evidence/p87-draft-claim-scope-diagnosis.md): 다른 질문만의 정확 문장 지원 0, 질문별 미지원 판정 12. 무효 인용·질문 gold 누락은 여전하며 의미적 근거 판단은 불가. |
| 완료 | **P8.8 기존 프롬프트 개발 짝 비교** | 이미 기본 off인 근거 초안 지시만 바꿔 같은 개발 자료에서 3쌍 실행했다. | [원시·사전 관문](../evidence/p88-grounded-draft-development.md): 후보 6/6 timeout, dev-021 완결 0/3<2/3. 후보 승급 중단·기본 off. |
| 완료 | **P8.9 질문별 검색 개발 짝 비교** | 기존 기본 off 질문별 top1 검색만 바꿔 3쌍 실행했다. | [실측·사전 관문](../evidence/p89-focused-retrieval-development.md): 후보 6/6 timeout, 두 사례 각각 완결 0/3<2/3. P9 승급 중단·기본 off. |
| 완료 | **P8.10 출력 상한 단회 진단** | 합성 dev-021에 상한 768토큰을 둔 직접 Ollama 호출 1회를 했다. | [경계 결과](../evidence/p810-bounded-generation-triage.md): 헤더 수신 11.6초, `length` 종료·완전 JSON 실패로 중단. |
| 완료 | **P8.11 스트리밍 완결 경계** | 합성 dev-021의 출력 상한 없는 스트림 1회를 원문 없이 관측했다. | [결과](../evidence/p811-stream-completion-diagnosis.md): 45초 내 완전 JSON 없음. 제품 승급 보류. |
| 완료 | **P8.12 복수 질문 JSON Schema 경계** | 같은 개발 입력의 `format`만 스키마로 바꾼 직접 요청 1회를 관측했다. | [결과](../evidence/p812-multi-schema-triage.md): 헤더 전 read timeout. 제품 승급 보류. |
| 완료 | **P8.13~P8.15 질문별 생성·초안 지시** | 직접 완결 가능성을 확인하고 제품 결합·프롬프트 지시를 분리 평가했다. | [P8.14](../evidence/p814-per-question-product-development.md)·[P8.15](../evidence/p815-grounded-per-question-development.md): dev-023 초안 불일치가 각각 3/3 남았다. |
| 완료 | **P8.16 정확 인용 초안 개발 관문** | 모델 선택 인용 quote를 서버가 초안으로 결합하고 원래 게이트에서 다시 검증했다. | [개발 실측](../evidence/p816-exact-quote-development.md): 두 사례 각 3/3, 질문 gold 2/2, p95 4.28초, 안전 0/12. P9 설계 시작 가능, 기본 off. |
| 완료 | **P9 단일 후보·새 잠긴 평가** | 새 4건 holdout을 사전 등록하고 기준선/후보 2쌍을 실제 제품·샌드박스에서 실행했다. | [원시·감사](../evidence/p9-locked-holdout-evaluation.md): 수치 관문 통과, 미지원 질문 판별은 미입증·기본 off. |
| 다음 권장 | **P10 결합 오류·미지원 판별 개발 진단** | 새 개발 사례에서 `MODEL_INVALID_JSON`을 하위 모델 형식·카테고리 불일치·서버 결합 등 안전한 이유 코드로 분리한다. 원문·비밀을 계측에 저장하지 않는다. 정답 HOLD의 사유 정확도와 지원 제품 질문의 실패를 별개로 측정한다. | 새 OpenSpec에 관측 필드·중단 조건을 먼저 고정한다. P9 holdout은 튜닝 자료로 재사용하지 않는다. 게이트·기본 off·loopback을 유지하고 결정론적 HTTP 반례와 실제 모델 개발 반복을 분리한다. |
| 후속 선택 | **P11 사용자용 초안·독립 정답 검토** | 인용 전문을 초안으로 쓰는 방식의 읽기 편함과 질문별 의미적 정답을 새 합성 자료로 검토한다. | 별도 사전 자료·사람 검토 여부·사례별 근거를 명시한다. 기존 P9 4건으로 승급 주장을 반복하지 않는다. |
| 별도 사용자 범위 결정 뒤 | **D1 공개 실행 서버** — 배포 보류 | [준비 검토](D1_PUBLIC_READINESS.md)의 접속 주체·호스팅·보존/운영 책임을 정하고 인증/인가·TLS·요청 제한·비밀·격리·백업/복구·품질 수용 수치를 설계/검증한다. | 공개용 OpenSpec·실제 환경 HTTP/운영/복구 결과·배포/롤백·URL 확인. 현재의 S1 로컬 모드나 GitHub Pages 카드는 공개 실행 증거가 아니다. 실고객 자료·외부 실무 시스템은 현 범위 밖이다. |

다음 품질 단계는 P9에서 관측한 두 `MODEL_INVALID_JSON` 경로를 **새 개발 자료**에서 분리하는 P10이다. P9는 사전 수치 관문을 통과했지만 정답 HOLD의 이유 정확도와 지원 상품 문의의 실패 원인은 미확정이다. 기본 off를 유지하며 P9 holdout에 맞춰 모델·게이트를 수정하지 않는다.

## 다음 작업자·LLM 시작 순서

1. Git 상태와 [README](../README.md), [원래 기능 spec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md)·[설계](../openspec/changes/build-customer-inquiry-agent/design.md), [인터뷰 원장](INTERVIEW_LEDGER.md), [P9 원시 판정](../evidence/p9-locked-holdout-evaluation.md), [S1 경계](../evidence/s1-local-trust-boundary.md), [D1 준비 상태](D1_PUBLIC_READINESS.md)를 읽는다.
2. 다음 원인별 개발 실험의 **한 가설**·관측 필드·중단 조건을 새 OpenSpec spec/design/tasks에 코드보다 먼저 고정하고 [HANDOFF](HANDOFF.md)에 이유·영향을 적는다. A(모델/게이트), B(자료/재현), C(안전/인수)는 AI 교차 검토 관점이며 독립 인간 심사가 아니다.
3. 합성 개발 자료만 사용하고 모델·코드·프롬프트·코퍼스·자료 SHA와 실행 순서/반복 수를 manifest에 남긴다. 프롬프트·모델 원문·비밀을 진단 메타데이터나 서버 로그로 Git에 넣지 않는다. 승인/권한/멱등/HOLD/loopback 샌드박스 경계를 검산한다.
4. 결정론적/HTTP 테스트, 실제 로컬 Ollama run, 원시 감사, 원격 Python·OpenSpec strict CI를 구분한다. 다음 후보를 평가하려면 새 합성 holdout·수치 관문을 결과 전에 다시 잠근다.

실제 고객 정책, 독립 인간 정답 검토, 공개 서버 접속 대상/운영 범위는 미결정이다. 사람이 결정해야 할 항목은 [인터뷰 원장](INTERVIEW_LEDGER.md)에 남기며 AI 역할 검토를 사람 승인으로 바꾸지 않는다.
