# P18 실제 모델 시연 영상·범위 구분 카드 게시 기록

## 게시

카드 저장소 `junwoo1206112.github.io` `main`에 커밋 `13d9817`(2026-12-28)을 게시했다:

- **`p18-real-demo.webm`** (9,441,800 bytes, SHA-256 `ce6b05af…`, 80.7초, 1440×900) — 실제 로컬 Ollama `qwen2.5:3b` 제안 생성 → 승인 전 실행 차단(409) → 근거·인용 검토 → 검토자 승인 → 실제 샌드박스 티켓 POST·GET(live) → 상충 정책 HOLD → HOLD 승인 차단(409)의 완결 흐름
- **`customer-inquiry-real-demo.html`** — 실제 모델 시연 재생 페이지(범위 고지: 합성 문의·로컬 모델·loopback 샌드박스, 실제 고객 운영·외부 LLM API가 아님)
- **카드 갱신** — 요약·상세를 실제 모델 중심으로 재작성, 링크에 실제 모델 시연(80.7초)·fixture 시연(57.6초)·P14.1 평가·알려진 한계 4종 구분 배치
- **캐시 무효화** — `script.js?v=12`

## 녹화 검증 (2026-12-28)

`scripts/record_p18_real_demo.py`는 네이티브 로컬 스택(실제 Ollama 제공자·별도 포트)을 직접 부팅하고 Playwright Chromium 1440×900으로 [녹화](p18-real-demo.json)했다. 녹화 중 실제 HTTP 검증 5개: 배송 문의 실제 모델 PROPOSED ✓, 무승인 실행 409 NOT_APPROVED ✓, 승인 후 실제 샌드박스 티켓 POST→GET live ✓, 상충 정책 HOLD ✓, HOLD 승인 409 GATE_HOLD_BLOCKS_APPROVAL ✓. 배너는 "합성 문의 · 실제 로컬 Ollama qwen2.5:3b 제안 · 실제 loopback 샌드박스"로 범위를 명시했다. 영상은 로컬 Chromium에서 80.7초·1440×900 재생을 확인했다.

## 공개 화면 검증 (2026-12-28)

앱 내 Chromium 브라우저로 두 페이지를 확인했다:

- **`customer-inquiry-real-demo.html`**: "REAL LOCAL MODEL DEMO · 80.7초" 헤딩·비디오 소스 URL(gitHub raw → 제품 저장소 `docs/media/p18-real-demo.webm`) 확인. 콘솔 오류 0.
- **`portfolio.html` 카드**: 요약·상세가 실제 모델 중심으로 렌더링. 링크 4종 — "실제 모델 시연 (80.7초)"→재생 페이지, "fixture 시연 (57.6초)"→기존 fixture 데모, "P14.1 holdout 평가"→결합 평가 증거, "알려진 한계"→KNOWN_LIMITS — 확인. 콘솔 오류 0.

## 범위 구분 표현

카드 상세는 (1) 실제 로컬 모델 제안·서버 근거 게이트·사람 승인·실제 샌드박스 HTTP의 실측 흐름 (2) fixture 계약 22/22·차단 13/13은 고정 fixture 점수이며 실제 모델 품질이 아님 (3) 실제 고객 성과·공개 실행 서버·외부 LLM API 검증은 범위 밖 — 세 층위를 한 문단에 구분했다. 시연 재생 페이지도 동일 구분을 상단 고지로 유지한다.
