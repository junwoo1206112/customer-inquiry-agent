# 남은 페이즈 — 포트폴리오 마감과 후속 구현

**P8 갱신 (2026-12-20):** [복수 질문 개발 진단](../evidence/p8-multi-question-diagnosis.md)은 3건×2회에서 제품 타임아웃 4·게이트 HOLD 2를 분리했다. 내부 정체의 단일 원인이 확정되지 않아 P9 후보 선정은 보류한다. 아래 P8 ‘후속/미착수’ 문장은 F1 마감 당시 계획 기록이다. 다음은 P9를 바로 실행하는 것이 아니라 제품 비스트리밍 단계 계측·개발 사례 확장으로 원인을 확인하는 일이다.

**현재 갱신 (2026-12-20):** F0→F1 정적 포트폴리오 게시·검증을 완료했다. [F1 증거](../evidence/f1-portfolio-publication.md)와 [상태 체크](../openspec/changes/audit-portfolio-release/tasks.md)가 현재 원천이며, 아래 표의 F0/F1 ‘대기’와 PR 초안 상태는 19:45 UTC 당시 계획 기록이다. 다음 선택 작업은 P8→P9 로컬 품질 조사, S1은 사용 환경 확대 시, D1은 공개 실행 서버를 별도 결정할 때다.

기준: 2026-12-20 19:45 UTC. 계획 작성 전 기준 커밋 `dd314cc91c10f37037c1871d8f15bfd555ee5364`. [마감 점검](../evidence/portfolio-release-audit.md)과 [P7 평가](../evidence/p7-model-wait-evaluation.md)를 읽은 뒤 시작한다. 체크박스의 단일 상태 원천은 [포트폴리오 F0–F1](../openspec/changes/audit-portfolio-release/tasks.md)과 [품질·안전 P8–P9/S1/D1](../openspec/changes/harden-quality-evidence/tasks.md)이다. 이 문서는 인수용 순서도이며 완료를 대신 선언하지 않는다.

## 현재 상태

- 프로젝트 저장소의 로컬 합성 MVP·P0–P7 및 마감 전 감사 문서가 완료됐다. 계획 갱신 커밋 `e49c6e969079ecd70f626d831c604344a6219dfa`의 [Actions run 50671700527](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50671700527)은 Python 테스트·Compose 노출 검사·OpenSpec CLI strict 성공이다. CI는 실제 Ollama나 GitHub Pages 게시를 실행하지 않는다.
- [사이트 카드 PR #1](https://github.com/junwoo1206112/junwoo1206112.github.io/pull/1)과 [재생 페이지 PR #2](https://github.com/junwoo1206112/junwoo1206112.github.io/pull/2)는 병합·게시됐고, [F1 공개 증거](../evidence/f1-portfolio-publication.md)에 Pages 결과·브라우저 관찰을 남겼다.
- 최신 별도 합성 P7 최종 짝은 기대 티켓 1/16→1/16, 복수 질문 0/4→0/4였다. 25초 옵션과 P5/P6 등 품질 후보는 기본 off다. 2026-12-15의 5/16은 다른 자료·안전 보강 전 코드 결과로, 성능 추세가 아니다.
- 실제 고객 자료·실무 시스템·공개 실행 서버는 이 저장소의 현재 범위 밖이다. `synthetic=true`와 PII 패턴 검사는 실제 개인정보 부재의 증명이 아니다.

## 순서와 의존성

| 페이즈 | 상태·시작 조건 | 끝낼 작업 | 종료 증거 |
|---|---|---|---|
| **F0 공개 카드 게시** — 마감 필수 | 완료 | 과거/최신 수치·fixture·로컬 경계·링크의 diff 검토, 병합·Pages 배포 확인 | [PR·merge SHA·Pages run/job](../evidence/f1-portfolio-publication.md) |
| **F1 실제 공개 화면·마감 인수** — 마감 필수 | 완료 | 홈페이지/포트폴리오 카드 1440/390 렌더링, 링크, 영상 전체 재생, 증거·인수 갱신 | [공개 URL·시각·캡처·재생·프로젝트 CI](../evidence/f1-portfolio-publication.md) |
| **P8 복수 질문 원인 진단** — 후속 로컬 품질 | 진단 완료, 단일 내부 원인 미확정 | 개발 자료에서 분절→검색→모델 첫 출력/완료→형식/인용/명령→HOLD를 분리하고 2회 반복 | [사례별 원인·중첩·분모·경과·환경](../evidence/p8-multi-question-diagnosis.md). P9 후보 보류 |
| **P9 단일 후보·새 잠긴 평가** — 후속 로컬 품질 | **보류:** P8 단일 원인 미확정. 추가 제품 단계 계측·개발 반복 필요 | 원인 확인 뒤 후보 한 가지와 수치 게이트·새 합성 holdout 정답/SHA를 결과 전 잠금. 같은 조건의 실제 모델 짝·반복 평가와 안전 감사 | 새 OpenSpec·사전 등록, 독립 인간 주석 여부, 원시 run·비교 JSON·전체/복수 질문 성공·HOLD/POST·지연·CI. 미달 시 기본 off |
| **S1 로컬 신뢰 경계** — 조건부 | 신뢰하는 단일 호스트 밖 사용 또는 더 넓은 안전 보증이 필요할 때 | 자기 선언·PII 패턴 한계, 인증 없는 조회, 샌드박스 직접 POST·기본 토큰을 별도 계약으로 보강 | 실패 전후 합성 HTTP 반례, 승인/HOLD/멱등 회귀, 위협 모델·OpenSpec·CI. 실고객 입력 허가 아님 |
| **D1 공개 실행 서버** — 별도 결정 | 사용자가 정적 사이트와 다른 실행 서버를 명시적으로 원할 때. S1 등 보안 선행 조건 필요 | 인증·인가·비밀·rate limit·TLS/네트워크·영속성/복구·품질 수용 기준을 새 OpenSpec과 검증 계획으로 확정 | 범위 결정·위협 모델·HTTP/운영 검증·배포 기록. Pages/Compose 성공을 대체 증거로 사용 금지 |

F0→F1은 **포트폴리오 마감의 필수 경로**로 수행했다. P8→P9와 S1은 별도 후속 구현이고 서로의 결과를 완료로 간주하지 않는다. D1은 현 로컬 전용 결정에서 자동 진행되지 않는다.

## 다음 작업자 체크 순서

1. `git status --short`, 위 두 OpenSpec tasks, [인터뷰 원장](INTERVIEW_LEDGER.md), [마감 감사](../evidence/portfolio-release-audit.md)를 확인한다. PR #1의 최신 상태와 공개 카드 소스를 다시 읽어 이 문서의 시점 기록을 현재 사실로 오인하지 않는다.
2. F0/F1의 [게시·공개 브라우저 증거](../evidence/f1-portfolio-publication.md)와 프로젝트 최종 CI를 확인한다. 프로젝트 저장소 CI를 사이트 배포로 대체하지 않는다.
3. 다음 품질 작업을 요청받으면 P8 원인 진단의 OpenSpec과 새로운 재현 자료를 먼저 준비한다. 공개 P7 holdout을 승급 자료로 재사용하지 않는다.
4. P8/P9 또는 S1/D1을 시작할 때는 해당 범위의 OpenSpec spec·design·tasks와 `docs/HANDOFF.md`의 이유·영향을 코드보다 먼저 수정한다. 독립 인간 판단이 필요한 정책은 원장에 미결정으로 남긴다. 기존 모델 run·합성 자료의 수치를 새 변경 결과로 복사하지 않는다.
