# P9 후보 선택 관문 — 보류

[P8.2 사전 계약](../openspec/changes/diagnose-repeated-product-failures/specs/repeated-diagnosis/spec.md)과 [15회 제품 원시 검산](p82-repeat-audit.json)에서 chat read timeout 9/15, 응답 후 인용·초안/명령 게이트 실패 6/15, `dev-023`의 검색 정답 근거 1/2 노출이 분리됐다. HTTPX read timeout만으로 Ollama 내부 생성 원인을 특정할 수 없다. 기대 티켓 호출 12건 중 성공 0이며 빠른 HOLD도 성공이 아니다.

따라서 **단일 원인·개선 대상은 미확정**이다. P9의 후보 구현, 새 승급 holdout 작성·짝 평가, 기본값 변경을 시작하지 않는다. 이는 P9를 완료한 결과가 아니라 시작 조건을 검사해 **보류한 판정**이다. P5/P6/P7/Q2 옵션은 기존 기본 off로 남는다. 새 후보를 선택하려면 먼저 제품과 동일한 조건에서 모델 서버 처리/전송 지연을 구분하고, 별도로 검색·인용/초안/명령 실패를 판별한 개발 증거가 필요하다. 그 뒤 새 OpenSpec에 후보 한 가지·수치 안전/성공/지연 게이트와 독립 합성 holdout을 결과 전에 고정한다. 기존 공개 holdout으로 후보를 선택하지 않는다.
