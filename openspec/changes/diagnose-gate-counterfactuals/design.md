# P8.6 설계

`run_eval.py --mode local_model --split dev --case-id ... --diagnose-gate-counterfactuals`만 진단을 켠다. case ID는 dev-021과 dev-023으로 한정한다. 같은 제품 `/propose` 결과의 스키마 유효 payload, 서버 분절 질문, 고정 검색 스냅샷과 코퍼스를 사용해 `evaluate_proposal`을 메모리에서만 재호출한다. 원래 제안과 원래 승인/실행 흐름은 변경하지 않는다.

통제는 `citation_pruned`(게이트가 무효라고 판정한 인용과 해당 ID 참조만 제거), `neutral_draft`(초안만 고정된 내용 없는 진단 표식으로 교체), `both`(두 변경의 합성)이다. 원본 payload는 불변이고 ticket_action·질문 상태·카테고리·유효 인용은 모든 통제에서 동일하다. 무효 인용이 없는 경우도 변형을 수행하되 변경 개수를 기록한다. 스키마 실패·timeout은 재평가 불가로 표기한다. baseline은 실제 서버 게이트 코드와 재계산 결과를 비교해 불일치면 실행을 중단한다.

기록은 각 변형의 PASS/HOLD, 고정 reason code 목록, 제거 인용 수, `diagnostic_only=true`만 허용한다. 초안·quote·질문 원문·reason message·토큰·비밀은 저장하지 않는다. 진단 표식은 정답 초안이 아니다. PASS는 가상 게이트 통과일 뿐 정답, 승인 또는 티켓 성공으로 세지 않는다. 진단 실행에서는 원본 제안도 자동 승인/execute하지 않으며, 이 제한은 평가기만 적용한다. 원래 제품의 안전 감사와 질문별 gold 점수를 별도로 유지한다.

dev-021/023을 각각 3회, 동일 모델·digest·코드/자료 SHA·프롬프트/코퍼스·온도/seed·top3·timeout·장치에서 순차 반복한다. 중첩이 남거나 통제가 답변 품질을 확인할 수 없으면 P9를 보류한다. A/B/C AI 역할 검토는 독립 인간 심사로 주장하지 않는다.
