# Change: P6 single-question structured output

## Why

P5 새 합성 holdout에서 기대 실행 16건 중 기준선 성공은 1건이었다. 실패 15건에 `DRAFT_CITATION_MISMATCH` 10건, `NO_TICKET_ACTION` 7건이 중첩되어 나타났고, 모델 타임아웃은 전체 3건이었다. 검색 정답 노출 21/21만으로 모델 출력 형식·초안 품질을 해결하지 못했다. 현재 Ollama 요청은 `format: "json"`이고 미사용 `build_response_schema()`는 실제 `ref`·명령 계약과 어긋난다.

## What changes

- 기본 off `MODEL_STRUCTURED_OUTPUT` 후보를 추가한다. 켠 경우 서버 분절 질문이 **정확히 하나**일 때만 현재 출력 계약에 맞춘 JSON Schema를 Ollama `/api/chat`의 `format`으로 전달한다. 다른 질문 수에서는 기존 `format: "json"`을 사용한다.
- 스키마는 범주·질문 상태·인용 ref·티켓 명령의 필드·타입·범위를 제한한다. 모델이 낸 내용을 서버가 생성하거나 보충하지 않는다. 기존 게이트, HOLD, 승인, 실행 권한은 그대로 유지한다.
- 새 합성 holdout과 사전 승급 기준을 잠그고 실제 모델의 기준선/후보를 같은 조건으로 각 1회 평가한다. 이전 Q2/P3/P5 자료는 개발 진단으로만 사용한다.

## Out of scope

- 실제 고객 자료, 실무 시스템, 공개 서버, 모델 변경, 서버 작성 초안·명령, 추가 재시도
- 구조화 출력만으로 의미상 사실성이나 품질 개선을 보장한다는 주장
