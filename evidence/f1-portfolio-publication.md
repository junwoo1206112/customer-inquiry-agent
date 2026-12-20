# F0–F1 공개 포트폴리오 게시·검증 — 2026-12-20

## 범위와 배포

정적 포트폴리오 카드만 공개했다. 실행 서버·실고객 자료·실무 시스템은 공개하지 않았다. A(로컬 안전 경계), B(재현·수치), C(방문자 화면)를 교차 확인한 AI 검토이며 독립 인간 심사가 아니다.

| 변경 | 사이트 merge SHA | Pages 배포 |
|---|---|---|
| [카드 PR #1](https://github.com/junwoo1206112/junwoo1206112.github.io/pull/1): fixture 22/22와 과거 실제 모델 5/16, 최신 별도 합성 P7 1/16의 구분·출처·로컬 전용 한계 | `a5a575949ffeed232f519c10df61efab303f671d` | [run 50689314995](https://github.com/junwoo1206112/junwoo1206112.github.io/actions/runs/50689314995) `completed/success`; build/report/deploy 성공 |
| [재생 페이지 PR #2](https://github.com/junwoo1206112/junwoo1206112.github.io/pull/2): 카드 영상 링크와 공개 `<video>` 플레이어 | `442941a246f7443ee7d501e5882330363045ac4e` | [run 50689951025](https://github.com/junwoo1206112/junwoo1206112.github.io/actions/runs/50689951025) `completed/success`; build/report/deploy 성공 |

카드 최초 게시 후 GitHub `blob/main/docs/media/r3-demo.webm` 링크는 HTTP 200이었지만 Chromium에서 `<video>` 요소가 0개였다. 따라서 그 응답만으로 ‘영상 재생 가능’을 주장할 수 없어 별도 [공개 재생 페이지](https://junwoo1206112.github.io/customer-inquiry-demo.html)와 카드 링크를 추가했다. 원본 영상은 변경하지 않았다. 로컬 `docs/media/r3-demo.webm` SHA-256은 `f1e1c754ab1149e6df37b977a2de183e85df14a1a9a04bad03fe2fa1e6ace27c`로 [R3 manifest](r3-video-manifest.json)와 같다.

## 공개 화면·링크·재생 관찰

2026-12-20 22:44 UTC 기준 공개 [홈](https://junwoo1206112.github.io/)·[포트폴리오](https://junwoo1206112.github.io/portfolio.html)·재생 페이지는 각각 GET 200이었다. Chromium/Playwright에서 포트폴리오 1440×900·390×844, 홈 390×844를 읽었다. 카드에 최신 1/16과 fixture/로컬 범위가 표시되고, `script.js?v=9`의 영상 링크가 재생 페이지를 가리켰다. 세 화면 모두 가로 넘침과 JavaScript page error가 없었다. [포트폴리오 1440](f1-published-portfolio-1440.png), [포트폴리오 390](f1-published-portfolio-390.png), [홈 390](f1-published-home-390.png) 캡처를 보존했다. 최초 카드 화면 캡처는 v8 시점이며 v9는 영상 링크만 변경했다. v9 링크·문구·오류를 공개 페이지에서 다시 확인했다.

카드의 [최신 P7 평가](https://github.com/junwoo1206112/customer-inquiry-agent/blob/main/evidence/p7-model-wait-evaluation.md), [Docker 증거](https://github.com/junwoo1206112/customer-inquiry-agent/blob/main/evidence/r1-compose-runtime.md), [원격 CI 증거](https://github.com/junwoo1206112/customer-inquiry-agent/blob/main/evidence/r2-remote-ci.md)와 [원본 WebM](https://raw.githubusercontent.com/junwoo1206112/customer-inquiry-agent/main/docs/media/r3-demo.webm)은 GET 200이었다. 원본 응답은 `audio/webm`, 6,674,945바이트다. 공개 플레이어 페이지는 fixture·합성 자료·로컬 샌드박스 범위를 표시한다.

공개 플레이어를 Chromium에서 1440px과 390px로 열어 두 화면 모두 미디어 길이 57.6초·영상 1440×900·오류 없음·가로 넘침 없음·JavaScript 오류 0을 확인했다. 데스크톱은 재생 시작 후 1.51초를 관찰했고, 모바일은 `currentTime=57.6`, `ended=true`, 미디어 오류 없음으로 **전체 재생 완료**를 확인했다. [플레이어 1440](f1-published-player-1440.png), [플레이어 390](f1-published-player-390.png) 캡처를 보존했다. 이는 해당 시각 Chromium 관찰이며 모든 브라우저·네트워크에서의 재생 보증은 아니다.

## 해석과 남은 범위

프로젝트 커밋 `544bc81a5584cf0fa718f7f8ad5f03b9ee647d9c`의 [Actions run 50690635371](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50690635371)은 `completed/success`였다. Python tests, local Compose exposure, OpenSpec CLI 2.4.1 설치·strict 검증 단계가 모두 성공했다. 로컬 `pytest tests/test_openspec_validation.py tests/test_ui_and_docs.py -q` 6건, Ruff, `git diff --check`, README/docs/evidence/audit OpenSpec 상대 링크 누락 0건을 확인했다. CI는 실제 Ollama 평가나 Pages 재생을 실행하지 않으므로 위 브라우저 관찰과 구분한다.

fixture 계약 22/22는 실제 모델 품질이 아니다. 2026-12-15의 5/16과 최신 P7 1/16은 평가셋·코드가 달라 추세가 아니다. [P7 최종 평가](p7-model-wait-evaluation.md)는 복수 질문 성공 0/4이며 후보 기본값은 off다. 공개 실행 서버, 실제 고객 성과, 개인정보 완전 차단, 독립 인간 평가는 입증하지 않았다. 다음 선택 작업은 [P8 원인 진단](../docs/NEXT_PHASES.md)이다.
