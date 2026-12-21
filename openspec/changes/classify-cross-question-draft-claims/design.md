# P8.7 설계

`run_eval.py --mode local_model --split dev --case-id dev-021 --case-id dev-023 --diagnose-draft-scope`는 같은 제품 비스트리밍 경로를 실행하되 평가기가 자동 승인/execute하지 않는다. P8.6의 중립 초안은 쓰지 않는다. 서버 게이트가 반환한 유효 인용과 파싱된 **원래 초안**을 메모리에서 읽는다. 게이트의 기존 민감 문장 정규화/비교 함수를 사용해 각 SUPPORTED 질문의 인용으로 지원되지 않는 민감 문장만 검사한다. 다른 SUPPORTED 질문이 실제 참조한 유효 인용에서 그 문장이 지원되면 `other_question_support`, 그 외 유효 인용에만 있으면 `unreferenced_support`, 어느 유효 인용에도 없으면 `no_valid_support`로 센다. 한 문장은 질문마다 별도로 판정한다.

저장되는 결과는 `available|unavailable`, 고정 enum별 개수, 질문 인덱스, `diagnostic_only=true`만 허용한다. 원문·문장 해시·인용문·문서 제목·reason message·비밀은 저장하지 않는다. 응답 미완료/스키마 실패는 unavailable이다. 인용 유효성은 게이트의 정확한 quote/적용성 판정이며 의미적 질문 gold와 다르다. 분류의 문장 포함 판정은 일반 의미 추론이 아니다.

dev-021/023 각 3회, 순차 제품 호출을 같은 모델 digest·자료/프롬프트/코퍼스 SHA·seed/온도·top3·read timeout·장치에서 반복한다. 실제 제품 HOLD/승인/POST/티켓과 질문별 gold를 별도 검산한다. 감사에서는 인용 **출현 횟수**와 정답 인용이 하나라도 있는 **질문 수**를 별도 필드로 남겨 중복 인용을 질문 성공으로 세지 않는다. `other_question_support`만으로 게이트를 완화하지 않는다. `no_valid_support`가 남거나 질문 gold 누락·timeout 등 독립 실패가 남으면 P9 단일 후보를 보류한다. 독립 인간 정답 검토는 없다.
