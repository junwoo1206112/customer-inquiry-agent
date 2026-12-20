# 포트폴리오 마감 전 점검 — 2026-12-20

## 범위와 판정

[`audit-portfolio-release`](../openspec/changes/audit-portfolio-release/) 계약에 따라 프로젝트 README, OpenSpec/인수 기록, R3 영상·공개 카드, P7 원시 증거, 공개 링크를 교차 확인했다. A(안전 경계), B(증거·재현), C(포트폴리오 독자 경험)는 서로 다른 AI 검토 관점이며 독립 인간 심사가 아니다. 제품 실행 경로·모델·승인·샌드박스 코드는 변경하지 않았다.

**판정:** 로컬 합성 데모 포트폴리오로 제시할 수 있다. 공개 실행 서비스 또는 실고객 성과로 제시해서는 안 된다. 공개 사이트의 카드 설명 갱신은 [초안 PR #1](https://github.com/junwoo1206112/junwoo1206112.github.io/pull/1)에 준비했고, 아직 게시되지 않았다.

**2026-12-20 후속 결과:** 위 문장은 마감 전 시점 기록이다. 카드 PR #1과 영상 플레이어 PR #2가 게시됐으며, 실제 공개 화면·재생 검증은 [F1 기록](f1-portfolio-publication.md)에 있다. 아래 `v=7`·초안 캡처도 당시 점검 증거다.

## A/B/C 발견과 조치

| 관점 | 확인한 문제 | 조치·남는 경계 |
|---|---|---|
| A — 안전 | `synthetic=true`는 요청자가 선언하고, 현재 PII 정규식은 `+82 10-1234-5678`·`user @ example.com` 같은 변형을 놓친다. 문의 저장 뒤 목록·상세·이벤트·티켓 조회는 검토자 인증이 없다. 샌드박스 직접 POST는 별도 토큰만 검사한다. | README에 인식 패턴만 차단함을 밝히고 실제 개인정보 입력 금지, 신뢰하는 로컬 호스트 전제, 무승인 POST 0의 게이트웨이 평가 범위를 명시했다. 공개 실행 전에는 인증·비밀·입력 경계를 별도 설계해야 한다. |
| B — 증거 | P7 재현 예시가 이미 존재하는 `p7-final-*` 경로를 사용해 `run_eval.py`가 새 결과를 `-2`로 저장해도 비교기는 옛 결과를 읽었다. 비교 JSON `promote: true`가 기본값 on으로 오해될 수 있다. | README와 P7 보고서에 고유 실행 경로·실패 중단·같은 경로 비교를 넣고 `promote`는 사전 기계적 게이트 통과라고 정의했다. 권장 기본값은 off다. |
| C — 표현 | 공개 카드의 대표 실제 모델 수치 5/16은 2026-12-15 안전 보강 전 코드였고 최신 P7 1/16으로 가는 링크가 없었다. README 하단의 재현·후보 목록에 P7이 빠졌다. | 카드 초안에 과거 5/16과 최신 별도 합성 holdout 1/16을 병기하고 추세 해석을 금지했다. 최신 평가 링크로 교체했다. README 첫 화면에 최신 한계, 재현 명령·자료·후보 상태를 추가했다. |

## 검증 원본

- `python -m pytest -q` 전체 통과(실제 Ollama 조건 테스트 1건 skip), `python -m ruff check .` 통과, `python scripts/validate_openspec.py` 구조 검사 통과. 로컬에는 OpenSpec CLI가 없어 strict는 원격 CI에서 확인한다.
- README·docs·evidence 최상위 Markdown 21개에서 상대 링크 대상 누락 0건을 확인했다. 이 검사는 모든 외부 페이지의 내용 정확성을 보장하지 않는다.
- 현재 공개 포트폴리오 HTML·JS와 영상·P7·R1·R2 근거 링크에 HEAD HTTP 200을 확인했다. 공개 JS 원본은 사이트 저장소 `main`의 `script.js?v=7`이다. 새 문구는 아직 공개되지 않았다.
- 영상 [`r3-demo.webm`](../docs/media/r3-demo.webm)의 SHA-256은 `f1e1c754ab1149e6df37b977a2de183e85df14a1a9a04bad03fe2fa1e6ace27c`로 [R3 manifest](r3-video-manifest.json)와 일치한다. 이번 점검은 공개 영상의 브라우저 재생을 다시 실행하지 않았다. 2026-12-19의 전체 재생 증거는 [R3 기록](r3-publication.md)에 있다.
- P7 holdout LF SHA-256은 `81883c1f04b4517c2c4141e0e6e9e29887e1bdbc15b56a6720aeba09b155dd7f`로 사전 등록과 일치한다. [최종 비교](p7-paired-comparison.json)의 기대 티켓 1/16→1/16, 타임아웃 각 5건, p95 120,394.56→25,405.47ms를 재확인했다. 서로 다른 holdout의 5/16과 1/16은 성능 추세가 아니다.
- 초안 PR 브랜치 `codex/portfolio-release-audit`의 `portfolio.html`을 로컬 Chromium/Playwright로 1440×900·390×844에 렌더링했다. 첫 웹 카드 1개를 [데스크톱](portfolio-draft-card-desktop.png)·[모바일](portfolio-draft-card-mobile.png)로 저장했다. 두 화면에서 카드 링크 4개·가로 넘침 없음·JavaScript 오류 0을 확인했다. 이는 게시 후 GitHub Pages 렌더링 검증의 대체가 아니다.
- 점검 커밋 `70d0f49f4f5d5d3046392a3695590e03ffa927ba`의 [Actions run 50669703607](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50669703607)은 Python 테스트·Compose 노출 검사·OpenSpec CLI 2.4.1 strict 단계 모두 성공했다. CI는 실제 Ollama 평가나 사이트 초안 렌더링을 실행하지 않는다.

## 마감 전 공개 단계

초안 PR을 검토·병합한 뒤 실제 Pages 배포 run의 SHA/성공, 공개 카드의 최신 문구·링크·모바일 렌더링을 다시 확인해야 한다. 그 전까지는 기존 공개 카드가 과거 5/16 중심이다. 공개 실행 서버는 계속 범위 밖이다.
