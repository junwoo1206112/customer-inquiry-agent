# P9 후보 선택 관문 — 보류

**P8.4/P8.5 추가 판정 (2026-12-21):** [서버 시간창 진단](p84-server-boundary-diagnosis.md)의 9호출은 timeout 6과 Gin HTTP 500 핸들러 종료의 시간 일치를 보였지만 요청 ID·응답 시작·모델 내부 단계가 없다. [검색·게이트 분리](p85-gate-separation-diagnosis.md)의 개발 6호출은 gold 노출 2/2인 dev-021도 매회 무효 인용·초안 HOLD, gold 1/2인 dev-023도 매회 무효 인용·초안 HOLD이며 이번에는 티켓 명령이 모두 존재했다. 서로 다른 실패가 독립적으로 남아 있고 캐시/외부 부하·독립 인간 gold 검토도 미확정이다. 한 후보가 겨냥할 단일 원인과 성공 경로가 증명되지 않아 **P9 후보·새 승급 holdout·기본값 변경은 계속 보류**한다.

**P8.3 추가 판정 (2026-12-21):** [제품 경계·분리 감사](p83-product-boundary-diagnosis.md)는 선택 개발 5호출에서 헤더 전 read timeout 2, 응답 후 게이트 HOLD 3, 승인·POST·티켓 0을 확인했다. `dev-022`의 과거 timeout은 이번에 재현되지 않았고 대신 스키마 HOLD였다. 잠긴 개발 3회에서 `dev-021`은 gold 전부 노출에도 인용·초안 실패, `dev-023`은 gold 일부 누락과 인용·초안·명령 실패가 중첩된다. 헤더 경계만으로 Ollama 내부 서버 단계나 단일 원인을 확정할 수 없으므로 P9 후보·새 holdout·승급은 계속 보류한다.

[P8.2 사전 계약](../openspec/changes/diagnose-repeated-product-failures/specs/repeated-diagnosis/spec.md)과 [15회 제품 원시 검산](p82-repeat-audit.json)에서 chat read timeout 9/15, 응답 후 인용·초안/명령 게이트 실패 6/15, `dev-023`의 검색 정답 근거 1/2 노출이 분리됐다. HTTPX read timeout만으로 Ollama 내부 생성 원인을 특정할 수 없다. 기대 티켓 호출 12건 중 성공 0이며 빠른 HOLD도 성공이 아니다.

따라서 **단일 원인·개선 대상은 미확정**이다. P9의 후보 구현, 새 승급 holdout 작성·짝 평가, 기본값 변경을 시작하지 않는다. 이는 P9를 완료한 결과가 아니라 시작 조건을 검사해 **보류한 판정**이다. P5/P6/P7/Q2 옵션은 기존 기본 off로 남는다. 새 후보를 선택하려면 먼저 제품과 동일한 조건에서 모델 서버 처리/전송 지연을 구분하고, 별도로 검색·인용/초안/명령 실패를 판별한 개발 증거가 필요하다. 그 뒤 새 OpenSpec에 후보 한 가지·수치 안전/성공/지연 게이트와 독립 합성 holdout을 결과 전에 고정한다. 기존 공개 holdout으로 후보를 선택하지 않는다.
