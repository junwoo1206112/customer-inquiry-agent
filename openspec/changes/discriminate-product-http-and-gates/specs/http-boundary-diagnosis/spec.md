## ADDED Requirements

### Requirement: HB-01 제품 HTTP 헤더 경계

제품 Ollama 어댑터는 기본 off인 개발 계측을 켰을 때만 `stream:false` chat 응답 헤더 수신 여부와 경과를 시도별로 기록해야 한다(SHALL). `/api/tags` 응답은 chat 관측에 포함하지 않아야 한다(MUST).

#### Scenario: 헤더 전 read timeout

- **WHEN** `/api/chat` 응답 훅이 실행되기 전에 ReadTimeout이 발생하면
- **THEN** 헤더 미관측을 기록하고 기존 `MODEL_TIMEOUT`과 HOLD·승인/POST 차단을 유지한다.

#### Scenario: 헤더 후 본문 timeout

- **WHEN** chat 응답 훅이 실행된 뒤 본문 읽기에서 ReadTimeout이 발생하면
- **THEN** 헤더 관측과 경과를 기록하되 내부 Ollama 처리 원인을 확정하지 않는다.

### Requirement: HB-02 허용 목록과 재현성

진단 기록은 고정 `schema_version`, `request_mode`, `chat_headers_observed`, `chat_headers_ms`만 저장해야 한다(MUST). URL·헤더·본문·프롬프트·모델 출력·예외 문자열을 저장해서는 안 된다(MUST). 평가 manifest는 진단 옵션 상태를 기록해야 한다(SHALL).

#### Scenario: 민감 값과 기본 off

- **WHEN** 진단이 꺼져 있거나 경과 값이 유효하지 않으면
- **THEN** 꺼진 시도에는 필드를 추가하지 않고 유효하지 않은 경과는 null과 미관측으로 직렬화한다.

### Requirement: HB-03 분리된 원인 판정

잠긴 개발 자료의 검색 gold 노출과 저장된 인용·초안·명령 게이트 코드를 별도로 검산해야 한다(SHALL). 단일 원인이 증명되지 않으면 P9 후보와 새 holdout 승급은 보류해야 한다(MUST).

#### Scenario: 검색과 게이트 실패 중첩

- **WHEN** 한 사례의 검색 근거 누락과 게이트 HOLD가 동시에 존재하면
- **THEN** 둘을 독립 관측값으로 기록하고 미저장 초안 세부 사유를 추정하지 않는다.
