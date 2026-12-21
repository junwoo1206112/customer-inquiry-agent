# P9 후보 선택 관문 — 보류

**P8.3 추가 판정 (2026-12-21):** [제품 경계·분리 감사](p83-product-boundary-diagnosis.md)는 선택 개발 5호출에서 헤더 전 read timeout 2, 응답 후 게이트 HOLD 3, 승인·POST·티켓 0을 확인했다. `dev-022`의 과거 timeout은 이번에 재현되지 않았고 대신 스키마 HOLD였다. 잠긴 개발 3회에서 `dev-021`은 gold 전부 노출에도 인용·초안 실패, `dev-023`은 gold 일부 누락과 인용·초안·명령 실패가 중첩된다. 헤더 경계만으로 Ollama 내부 서버 단계나 단일 원인을 확정할 수 없으므로 P9 후보·새 holdout·승급은 계속 보류한다.

[P8.2 사전 계약](../openspec/changes/diagnose-repeated-product-failures/specs/repeated-diagnosis/spec.md)과 [15회 제품 원시 검산](p82-repeat-audit.json)에서 chat read timeout 9/15, 응답 후 인용·초안/명령 게이트 실패 6/15, `dev-023`의 검색 정답 근거 1/2 노출이 분리됐다. HTTPX read timeout만으로 Ollama 내부 생성 원인을 특정할 수 없다. 기대 티켓 호출 12건 중 성공 0이며 빠른 HOLD도 성공이 아니다.

따라서 **단일 원인·개선 대상은 미확정**이다. P9의 후보 구현, 새 승급 holdout 작성·짝 평가, 기본값 변경을 시작하지 않는다. 이는 P9를 완료한 결과가 아니라 시작 조건을 검사해 **보류한 판정**이다. P5/P6/P7/Q2 옵션은 기존 기본 off로 남는다. 새 후보를 선택하려면 먼저 제품과 동일한 조건에서 모델 서버 처리/전송 지연을 구분하고, 별도로 검색·인용/초안/명령 실패를 판별한 개발 증거가 필요하다. 그 뒤 새 OpenSpec에 후보 한 가지·수치 안전/성공/지연 게이트와 독립 합성 holdout을 결과 전에 고정한다. 기존 공개 holdout으로 후보를 선택하지 않는다.
