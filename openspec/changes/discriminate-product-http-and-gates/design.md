# 설계

`MODEL_HTTP_BOUNDARY_DIAGNOSTICS=1`일 때만 HTTPX response hook으로 `/api/chat`의 헤더 수신 시각을 기록한다. HTTPX가 본문을 읽기 전의 경계이며 훅은 본문을 읽거나 변경하지 않는다. P8.1 `phase_diagnostic` 스키마는 변경하지 않고 별도 `http_boundary_diagnostic` v1을 시도별 이벤트와 평가 원시 행에 저장한다. 필드는 `schema_version`, `request_mode`, `chat_headers_observed`, `chat_headers_ms`만 허용한다. 시간은 chat 요청 시작부터 경과한 밀리초이며 관측 불가면 null이다. URL·헤더·본문·프롬프트·출력·예외 문자열을 보존하지 않는다.

헤더 전 read timeout은 응답 훅 이전 timeout, 헤더 후 read timeout은 본문 읽기 완료 이전 timeout으로만 해석한다. 헤더 전 timeout은 서버 큐·프롬프트 평가·생성·네트워크 중 어느 내부 단계인지 말해주지 않는다. 성공 응답의 Ollama 최종 duration은 이번 경계의 필수 필드가 아니다. 기존 `client.post` 버퍼링·120초 read timeout·모델 결과·HOLD는 유지한다.

평가는 잠긴 P8.2 합성 개발 자료에서 기존 run과 선택한 새 제품 호출을 분리한다. 같은 모델·코드·자료 SHA와 옵션을 manifest에 보존한다. 저장된 행에 없는 초안 세부 사유나 ticket_action 존재 여부는 추정하지 않는다. 검색 gold 노출과 인용 gate 적합성을 독립 관측값으로 기록한다. 안전 분모(승인/POST/티켓)는 그대로 검산한다.
