# Tasks: portfolio release audit

- [x] A/B/C review, live link/source checks, and dated evidence inventory are recorded with limitations. (`evidence/portfolio-release-audit.md`)
- [ ] Public card and README distinguish fixture, historical, latest model results and local trust boundaries. (README updated; site [draft PR #1](https://github.com/junwoo1206112/junwoo1206112.github.io/pull/1) awaits publication)
- [x] P7 reproducibility commands and `promote` wording are corrected and verified. (`README.md`, `evidence/p7-model-wait-evaluation.md`; unique output path guard)
- [ ] Tests, link/SHA checks, OpenSpec strict CI, public site rendering, and handoff are recorded. (local draft card rendered at 1440/390; [Actions run 50669703607](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50669703607) success; post-publication check pending)

## 남은 페이즈 — 포트폴리오 마감 필수

### F0 공개 카드 게시

시작 조건: [사이트 초안 PR #1](https://github.com/junwoo1206112/junwoo1206112.github.io/pull/1)이 open/draft이며 공개 `script.js?v=7`에는 최신 P7 문구가 없다. 초안 카드의 1440/390 렌더링은 `evidence/portfolio-draft-card-*.png`에만 입증됐다. 공개 게시 승인은 사용자의 마감 결정이다.

- [ ] PR diff에서 과거 5/16(안전 보강 전)과 최신 별도 합성 holdout 1/16의 출처·비추세 설명, fixture/로컬 경계, 최신 평가 링크가 맞는지 최종 검토한다.
- [ ] 사용자가 공개 반영을 결정하면 PR을 병합하고 **사이트 저장소**의 merge SHA와 GitHub Pages deploy run의 `completed/success`를 확인한다.

완료 증거: PR URL·merge SHA·Pages run ID/job 결과. 병합 전에는 공개 카드 수정 완료로 표시하지 않는다. 프로젝트 CI 성공은 Pages 배포 증거가 아니다.

### F1 게시 후 검증·마감 인수

의존: F0 완료. 공개 페이지를 실제 브라우저에서 다시 읽는다.

- [ ] 공개 홈페이지와 `portfolio.html`의 카드가 최신 문구·링크를 표시하는지 1440/390 화면에서 확인하고 캡처·시각·URL·오류를 보존한다.
- [ ] 영상/최신 모델 평가/Docker/CI 링크의 실제 목적지와 영상 재생 상태를 확인한다. R3의 과거 재생 결과를 이번 게시 결과로 옮기지 않는다.
- [ ] 새 `evidence/` 마감 기록에 공개 카드의 SHA·Pages 결과·브라우저 관찰·남은 제한을 남기고 README/HANDOFF/원장의 현재 상태와 이 변경의 위 두 체크박스를 갱신한다. 프로젝트 Python·OpenSpec strict CI를 확인한다.

완료 증거: 게시 후 화면, 링크/영상 확인, 프로젝트·사이트 각 CI, 깨끗한 Git 상태. 실제 Ollama 재평가는 이 카드 문구 수정의 완료 조건이 아니다.
