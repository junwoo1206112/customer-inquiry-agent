# P8.5 설계

평가 전용 사례 행에 model_ticket_action_present(bool|null), model_question_statuses(기존 actual_questions), draft_mismatch_kinds(고정 enum: other_category, category_evidence, sensitive_claim), citation_gate_valid 및 question_gold_match(기존 구조에서 계산)를 추가한다. 모델 응답이 스키마 실패/timeout이면 null 또는 빈 목록으로 두고 임의 본문·초안·quote·reason message/claim은 복사하지 않는다. 평가 코드는 게이트의 고정 reason message를 허용 목록에만 매핑하며 알 수 없는 경우 unknown으로 보존한다. 기존 제품 게이트·승인·도구 계약은 변경하지 않는다.

고정 합성 제안은 검색된 섹션 중 문의 적용 조건이 맞는 근거와 맞지 않는 근거를 각각 사용한다. 같은 질문/근거에서 초안만 바꾸는 반례, 같은 유효 제안에서 ticket_action만 null로 바꾸는 반례를 별도로 구성한다. 게이트 유효성과 질문별 gold 의미 적합성은 다른 판정으로 보존한다. 테스트의 결정론적 게이트 결과를 실제 모델 품질 수치로 합치지 않는다.

실제 모델은 dev-021/023을 잠긴 P8.2 개발 자료·기본 검색 top 3·동일 모델/프롬프트/코퍼스·seed/온도/timeout으로 각 최소 3회 순차 실행한다. run manifest, 질문별 검색 gold 노출, 모델 인용/상태/명령, 게이트 하위 이유, 승인/POST/티켓 분모를 검산한다. 결과가 중첩되면 단일 P9 후보는 보류한다.
