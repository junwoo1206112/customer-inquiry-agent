# P11.4 결과 전 설계

`MODEL_COMPONENT_CITATION_DIAGNOSTICS=0`이 기본이다. `MODEL_PER_QUESTION=1`·`MODEL_PHASE_DIAGNOSTICS=1`인 개발 호출에서만 v4 구성요소 사실에 `emitted_citation`의 고정값 `yes|no|unknown`을 추가한다. `selected_citation`은 인용 ID 선택이고 `emitted_citation`은 인용 객체 출력 여부다. 둘은 독립이며 상태·인용 내용의 의미적 유효성은 나타내지 않는다. 원문·인용문·초안·명령 요약·ID·토큰·URL은 추가 진단에 넣지 않는다. 제품 모델 요청·응답 스키마·검색·프롬프트·결합·게이트·승인·도구는 그대로다. manifest에 flag와 진단 버전 4를 기록한다.

새 자체 합성 개발 10건: 직접 답하는 부정 정책 2, 지원/지원 action 통제 2, 지원/지원 긍정 통제 1, 실제 미지원의 동일 category 3·교차 category 2. 질문별 top1과 답의 의미, 미지원 전체 코퍼스 답 부재, 과거·내부 정확 중복, LF SHA를 모델 호출 전에 잠근다. `MODEL_UNSUPPORTED_CATEGORY_HOLD=1`은 교차 category 하위 인용 실패를 관측하는 **개발 진단 설정**일 뿐 제품 승급이 아니다. 상태 지시와 action retry는 끈다. 10건×3회=30개 실제 로컬 모델·loopback 샌드박스 호출을 동일 코드/모델 digest/프롬프트/코퍼스/장치/seed/온도/timeout에서 수행한다.

감사는 30개 원시 행, gold, 고정 enum, selected/emitted 두 값, 단계, 정확한 HOLD 사유, 승인/인증 POST/DB 티켓/무승인 POST/중복/timeout/p95와 provenance를 재계산한다. 정답 미지원의 false PROPOSED·승인/POST/티켓, 무승인 POST, 중복 티켓, unknown 진단, timeout 중 하나라도 있으면 안전·진단 수용 실패다. 일반 MODEL_INVALID_JSON HOLD는 정확한 미지원 사유가 아니다. 지원 통제의 승인→POST→티켓과 HOLD 승인 409는 결정론적 HTTP 회귀로 검증한다.

후속 **단일 수정**의 시작 조건은 한 결함이 새 자료의 독립 사례 최소 2건에서 각각 3회 재현되고, 그 사례의 다른 필수 상태·category·근거·초안·action 계약은 충족됨을 확인하는 것이다. 복합 결함만 나오거나 안전/자료 관문이 실패하면 수정 후보를 임의로 선택하지 않고 P11.4 결과와 한계를 인수한다. 시작 조건을 만족하더라도 별도 P11.5 OpenSpec·새 개발셋·수치 관문을 결과 전에 잠그고 평가한다. P12는 새 holdout 승급 조건이 별도로 충족되기 전까지 보류한다.

첫 실행에서 두 `MODEL_TIMEOUT`이 나와 등록 관문에 실패했다. [재등록](../../../evidence/p114-preregistration-amendment.md)은 예비 30호출을 제외·보존하고 같은 자료/모델/수치 관문으로 정식 30호출을 전량 다시 수행한다. 감사기는 불완전한 하위 사실을 안전 실패로 남겨야 하며 원시 관계 검산을 중단해서는 안 된다.
