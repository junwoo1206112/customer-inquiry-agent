# P8.1 설계

## 관측 경계

`MODEL_PHASE_DIAGNOSTICS=1`인 로컬 개발 실행만 `ModelCallResult`에 버전 1의 고정 필드 `phase_diagnostic`을 붙인다. 기본값은 false다. Ollama `stream:false` 호출은 기존 요청·timeout·프록시/리다이렉트 차단을 유지한다. `digest_ms`는 `/api/tags` 조회의 경과, `chat_ms`는 `client.post` 시작부터 **본문 전체를 받은 뒤 반환**까지, `parse_ms`는 응답 JSON과 모델 내용 JSON 해석의 경과다. 미시작 구간은 `null`이다. `last_boundary`는 `target_validation|digest_lookup|chat_request|chat_response|response_parse|complete` 중 하나다.

`digest_outcome`은 `verified|not_installed|unverified|timeout|transport_error|invalid_response|not_started`, `chat_outcome`은 `not_started|response|timeout|transport_error|redirect|response_too_large|http_status`, `parse_outcome`은 `not_started|ok|http_json_invalid|missing_content|model_json_invalid`로 제한한다. `digest_timeout_kind`와 `chat_timeout_kind`는 `connect|write|read|pool|other|null`이다. 숫자는 유한한 비음수 ms와 효과적인 read 제한 초만 허용한다. 원문·프롬프트·문서·토큰·URL·헤더·응답 본문·예외 문자열은 진단 객체에 없다. 이벤트 직렬화 시 enum/숫자만 다시 허용 목록 검증한다.

HTTPX timeout 하위 클래스는 실패한 작업 종류만 나타낸다. 성공 시 connect/write/read 각각의 시간은 `client.post` 외부에서 분해할 수 없으며 `ReadTimeout`은 전체 호출 기한이 아니라 읽기 비활동 제한이다. digest 조회 오류는 기존과 같이 `unverified`로 흡수하고 chat을 계속하되, 진단이 켜졌을 때 digest outcome/timeout 종류를 남긴다. chat timeout은 기존 `MODEL_TIMEOUT` HOLD, 기타 실패와 파싱 오류는 기존 코드로 유지한다. 빠른 HOLD는 성공이 아니다.

## 전파·검증

고정 dataclass → `PROPOSAL_CREATED.model_attempts[].phase_diagnostic` → 평가 `cases.jsonl`로만 전달한다. 선택적 재제안은 각 시도를 따로 기록한다. 평가 manifest에 진단 옵션·코드 SHA·모델 digest·프롬프트/자료/코퍼스 버전을 남긴다. UI에 새 제어 흐름을 넣지 않는다.

합성 fake HTTP 주입으로 tags 정상/timeout/오류·chat connect/write/read/pool timeout·HTTP 오류/리다이렉트/본문 초과·응답/모델 JSON 오류를 검증한다. 단계 표지·allowlist·기존 오류 코드·HOLD·승인 409·샌드박스 POST 0을 확인한다. 고정 커밋에서 P8 개발 사례의 실제 로컬 모델을 **진단 옵션 on으로 단회** 실행해 성공과 timeout의 관측 행을 남긴다. 반복 분모 확대와 내부 원인 판정은 P8.2로 남긴다.
