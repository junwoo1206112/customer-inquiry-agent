# P11.3 미지원 category 충돌의 HOLD 사유 보존

P11.1에서 실제 미지원 질문은 올바르게 `UNSUPPORTED`였으나 다른 category로 하위 제안이 작성되어 `MODEL_INVALID_JSON`이 먼저 반환됐다. 기본 off의 좁은 서버 결합 후보가 이 질문의 상태를 보존하고 `QUESTION_UNSUPPORTED` HOLD로 전달하는지 검증한다. 지원 상태 오판과 티켓 성공은 이 변경의 성과로 세지 않는다.
