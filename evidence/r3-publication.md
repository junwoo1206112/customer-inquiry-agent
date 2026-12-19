# R3 시연 영상·포트폴리오 카드 증거 — 2026-12-19

## 시연 영상

- 파일: [`docs/media/r3-demo.webm`](../docs/media/r3-demo.webm), WebM/VP9, 1440×900, 25fps, 무음·화면 자막.
- 메타데이터 길이: **57.6초**, 크기 6,674,945 bytes, SHA-256 `f1e1c754ab1149e6df37b977a2de183e85df14a1a9a04bad03fe2fa1e6ace27c`.
- 2026-12-19 14:44:53 UTC에 Chromium `<video>`를 처음부터 끝까지 재생해 `currentTime=duration=57.6`, `ended=true`, `error=null`을 확인했다. Video Understanding으로 0~57.6초의 시작·중간·끝 프레임을 별도 검토했다. 한 차례 초안은 후반 HOLD 화면이 길어 폐기하고 새 Compose 볼륨에서 최종본을 다시 녹화했다.
- 녹화 환경: Docker Compose 프로젝트 `inquiry-r3-final-20261219`, fixture provider, 게이트웨이 `127.0.0.1:8000`, 컨테이너 내부 loopback 티켓 API. 화면은 합성 문의와 `fixture` 제안임을 상시 명시한다. 로그인 토큰은 화면 녹화 전에 별도 브라우저 context에서 입력하여 영상에 표시되지 않는다.
- 재현: 새 Compose 프로젝트에서 `docker compose -p <project> up --build -d` 후 `python scripts/record_r3_demo.py --compose-project <project>`. 녹화 스크립트만 선택적으로 `pip install playwright` 및 `playwright install chromium`이 필요하다. 새 볼륨이면 티켓 수가 0→0→1→1로 관찰된다. 실행별 ID와 수치는 [`r3-video-manifest.json`](r3-video-manifest.json)에 있다.

| 장면 | 화면·서버 확인 |
|---|---|
| 0~10초 | 합성 배송 문의 등록·제안 생성, 고정 fixture 모델 고지 |
| 10~16초 | 승인 전 실행 API `409 NOT_APPROVED`, 티켓 증가 0 |
| 16~21초 | PASS 게이트, 질문 판정·인용 원문·문서 버전 검토 |
| 21~26초 | UI 검토자 승인, 상태 `APPROVED` |
| 26~32초 | 승인 뒤 실제 샌드박스 POST→GET `200 live=true`, 티켓 1건 증가 |
| 32~44초 | 상충 정책 문의 `HOLD`, 승인 API `409 GATE_HOLD_BLOCKS_APPROVAL`, 티켓 증가 0 |
| 44~57.6초 | fixture 데모와 별도 실제 모델 holdout 성공 5/16의 범위 고지 |

녹화 자체는 실제 Ollama 평가가 아니다. 실제 모델 `qwen2.5:3b`의 자체 작성 합성 holdout 20건은 [별도 보고서](runs/20261215T145000Z_local_model_holdout_final/report.md)에서 기대 티켓 실행 **5/16**이며 2026-12-15 안전 보강 전 코드 결과다. 고정 fixture의 계약 22/22·보안 차단 13/13은 [다른 run](runs/20261219T_contract_hardened/report.md)의 수치이고 실제 모델 성공률이 아니다. 운영 고객 성과는 측정하지 않았다.

## 사이트 카드

- 게시 대상: `junwoo1206112/junwoo1206112.github.io`의 `index.html` 웹 프로젝트 미리보기와 `portfolio.html` 웹 프로젝트 목록 첫 카드.
- 카드에는 합성 자료, 로컬 `qwen2.5:3b`, 서버 게이트와 사람 승인, loopback 샌드박스, fixture 22/22·13/13과 별도 실제 모델 holdout 5/16, Docker Compose fixture 런타임과 GitHub Actions 모델 없는 테스트·OpenSpec 검증의 범위를 적었다.
- 연결: 프로젝트 README, 시연 영상, 실제 모델 holdout, R1 Docker 증거, R2 원격 CI 증거. 카드 본문 클릭은 저장소로, 별도 링크는 각 증거로 이동한다.
- 로컬 Chromium 렌더링 점검: `index.html`과 `portfolio.html`을 1440×900·390×844에서 각각 확인했다. 카드 3개·8개, 첫 카드 내용과 4개 증거 링크, JavaScript 오류 없음. 첫 시각 캡처에서 카드의 기존 `min-height:100%` 규칙이 링크를 밀어내는 결함을 발견해 `has-links` flex 규칙으로 수정하고 [데스크톱](r3-site-1440.png)·[모바일](r3-site-390.png) 캡처로 재확인했다.
- 게시 커밋: 프로젝트 `6e9ceb7cf70112daf498d2e310c2f683c710f433`([모델 없는 테스트·strict CI 성공](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50500797589)), 사이트 `eeb8cc502e1d2748e5de2d2bf97d36ecba1dc12f`([GitHub Pages 배포 성공](https://github.com/junwoo1206112/junwoo1206112.github.io/actions/runs/50500823812)). 두 run의 `head_sha`가 각 커밋과 일치한다.
- 프로젝트 CI의 `Run Python tests`·`Install OpenSpec CLI 2.4.1`·`Validate OpenSpec strict` 단계가 모두 성공했다. 사이트 run의 `build`·`report-build-status`·`deploy` job도 성공했다. 로컬 `python -m ruff check scripts/record_r3_demo.py`, `python -m pytest -q`(실제 Ollama 1건 skip), OpenSpec CLI 2.4.1 strict 재검증도 통과했다.
- 공개 확인: 2026-12-19 14:49 UTC 기준 [포트폴리오](https://junwoo1206112.github.io/portfolio.html)와 [홈페이지](https://junwoo1206112.github.io/)를 실제 Chromium에서 열어 첫 카드·근거 링크 4개·JavaScript 오류 없음을 확인했다. 사이트 JavaScript `?v=7`이 새 카드 문구를 전달하고, 공개 [영상 링크](https://github.com/junwoo1206112/customer-inquiry-agent/blob/main/docs/media/r3-demo.webm)가 HTTP 200으로 열렸다.

## 검증 경계

R3은 로컬 fixture 시연과 사실 기반 공개 설명이다. 실제 고객 정보·실무 시스템과 접속하지 않았고 공개 실행 서버를 배포하지 않았다. 외부 공개 서버의 인증·저장·rate limit·비밀 관리 등은 R4의 별도 OpenSpec 결정 대상이다.
