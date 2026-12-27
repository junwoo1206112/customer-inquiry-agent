# 로컬 포트폴리오 마감 재점검 — 2026-12-28

범위: `customer-inquiry-agent`의 로컬 합성 데모와 정적 포트폴리오 표시. 실제 고객 운영이나 공개 실행 서버 배포의 준비 판정은 아니다.

## 확인 결과

| 항목 | 관측 | 판정 |
| --- | --- | --- |
| 작업 트리·원격 기준 | 점검 시작 `main` 커밋 `8bd1d80011a9c64e48b9f959100c4cb49dad2e7f`, 추적 변경 0 | 통과 |
| 승급 기본값 | 환경변수 미설정 `Settings.from_env()`에서 제한 근거 계약·컴포넌트 수리 `True/True`, 명시적 `=0`에서 `False/False` | P17 결함 수정 확인 |
| 로컬 회귀 | `python -m pytest -q` 전체 성공(실제 Ollama opt-in smoke 1건 skip), `python -m ruff check app sandbox_app scripts tests` 성공 | 통과 |
| 로컬 노출·OpenSpec | `python scripts/check_local_exposure.py`는 게이트웨이 `127.0.0.1:8000`만 게시·샌드박스 미게시, 공식 CLI 2.4.1을 PATH에 둔 `python scripts/validate_openspec.py`는 모든 변경 strict 통과 | 통과 |
| 원격 CI | 커밋 `8bd1d80`의 [Actions 52151610685](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52151610685) 성공 | 통과; 실제 Ollama 평가 아님 |
| 공개 포트폴리오 | `portfolio.html`, `customer-inquiry-demo.html` HTTP 200; `script.js?v=11`에서 P14.1 링크 확인; 영상 WebM HEAD 200 | 링크 응답·HTML/JS 표시 검사 통과 |
| 시연 페이지의 낡은 최신 표기 | 이전에는 P7을 “최신”이라고 표시했다. [사이트 커밋 `d73627b`](https://github.com/junwoo1206112/junwoo1206112.github.io/commit/d73627b8162c4088160d1d2d5bbd78a5389b002f)에서 과거 P7과 이후 P14.1을 분리하고 현재 한계 링크를 추가했다. 공개 URL 재조회에서 새 문구 존재·`최신 P7` 부재 확인 | 수정·게시 확인 |

README의 P7 최신 표기와 인수 지도의 현재 기본값, 페이즈 목록의 과거 “P12~P13 계획” 표기도 이번 문서 정정에서 바로잡았다. 이전 개별 평가 보고서의 당시 판단은 수정하지 않았다.

## 마감 판정과 한계

**로컬 합성 데모·정적 포트폴리오 마감 가능.** 현재 제품 기본값은 제한 근거 계약·컴포넌트 수리 on이며, P14.1 이후 새 실제 모델 품질 평가는 없다. P14.1의 4/8→3/8은 해당 작은 합성 holdout의 결합 오류 사례 수이고 실고객 성과가 아니다. 독립 인간 gold/가독성 검토는 수행되지 않았다. 공개 실행 서버는 P16 결정에 따라 보류다. 새 정책·모델·공개 배포 범위는 [한계](../docs/KNOWN_LIMITS.md)와 [재검토 조건](../docs/PROJECT_STATE.md)에 따라 별도 OpenSpec으로 시작한다.

이번 공개 검사는 HTTP 응답·문구·링크 수준이다. 시연 페이지의 새 커밋에 대한 브라우저 시각·콘솔 검증은 별도 수행하지 않았다. 기존 포트폴리오 게시·화면 증거는 [P13 기록](p13-portfolio-publication.md)을 따른다.
