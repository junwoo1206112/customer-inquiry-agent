## ADDED Requirements

### Requirement: PD-01 Opt-in nonstreaming phase metadata

로컬 Ollama 제품 경로는 기본 off인 개발 진단 옵션에서만 `stream:false` 호출의 digest·chat·해석 단계와 고정 오류 종류·경과를 시도별로 남겨야 한다(SHALL). 진단을 켜도 기존 모델 요청·HOLD·승인·도구 동작은 바뀌어서는 안 된다(MUST).

#### Scenario: Chat read inactivity timeout

- **WHEN** digest 조회 뒤 chat 요청에서 HTTPX ReadTimeout이 발생하면
- **THEN** 진단은 chat 요청 단계·read timeout 종류·완료되지 않은 해석 구간을 표시하고 제안은 기존 `MODEL_TIMEOUT` HOLD이며 승인·POST는 0이다.

#### Scenario: Digest lookup times out

- **WHEN** tags 조회가 시간 초과되지만 chat 응답은 도착하면
- **THEN** digest는 기존처럼 `unverified`이고 chat은 계속 실행되며 tags 실패와 chat 결과가 별도 고정 필드로 기록된다.

### Requirement: PD-02 Metadata cannot carry content

진단 필드는 고정 enum과 유한 비음수 숫자만 저장해야 한다(MUST). 프롬프트, 문의·문서·모델 원문, 비밀, URL/헤더, 예외 문자열이나 임의 객체는 이벤트·평가 산출물에 들어가서는 안 된다(MUST).

#### Scenario: Untrusted diagnostic value

- **WHEN** 어댑터 또는 테스트 제공자가 허용 목록 밖의 문자열이나 수치를 진단 필드에 넣으면
- **THEN** 서버 직렬화는 그 값을 거부하거나 안전한 고정 상태로 바꾸고 원문을 저장하지 않는다.

### Requirement: PD-03 Interpret network phase honestly

`client.post`의 경과는 비스트리밍 응답 수신까지의 합계로 표기해야 한다(SHALL). HTTPX timeout 하위 클래스는 실패 종류로만 기록하며 연결·쓰기·서버 생성·읽기 각 성공 시간 또는 내부 모델 정체 원인의 증명으로 표시해서는 안 된다(MUST).

#### Scenario: P8.1 real model observation

- **WHEN** 잠긴 합성 개발 사례를 진단 옵션과 함께 실행하면
- **THEN** run manifest·사례별 시도에 모델 digest·코드/자료/프롬프트 버전, 관측된 단계·오류·경과와 안전 결과가 기록되고 이 단회 결과를 P9 승급으로 세지 않는다.
