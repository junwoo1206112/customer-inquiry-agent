## ADDED Requirements

### Requirement: SB-01 Parse only safe local server completion metadata

진단 도구는 기존 Ollama 서버 로그에서 정확히 일치하는 Gin POST /api/chat 완료 행의 시각·상태·처리 시간만 저장해야 한다(MUST). 프롬프트, 모델 출력, 헤더, 로그 원문, 임의 경로·호스트·예외 문자열을 산출물에 넣어서는 안 된다(MUST).

#### Scenario: Mixed sensitive log lines

- **WHEN** 로그 창에 요청 본문·다른 경로·임의 텍스트가 함께 있으면
- **THEN** 허용 목록 밖 행은 모두 버리고 저장 가능한 chat 완료 행만 고정 필드로 변환한다.

### Requirement: SB-02 Correlate conservatively with one product call

평가 도구는 사례 한 건씩 잠긴 조건에서 제품 요청을 실행하고 새 로그 창에 정확히 한 chat 완료 행이 있으며 시간창이 일치할 때만 조건부 시간 연계를 표시해야 한다(SHALL). 로그 회전·행 중복/부재·불일치 시 연계 실패를 기록해야 한다(MUST).

#### Scenario: Timeout and server handler exit

- **WHEN** 제품 read timeout과 서버 Gin 500 완료 행이 대조되면
- **THEN** 서버 핸들러 종료 시각/상태만 기록하고 서버 정상 응답 완료·내부 생성 원인으로 표시하지 않는다.

### Requirement: SB-03 Preserve safety and interpretation boundary

실제 모델 개발 반복은 코드·자료·모델 digest·장치·순서·분모 및 HOLD/승인/POST/티켓을 보존해야 한다(MUST). 요청 ID와 응답 시작 시각이 관측되지 않으면 내부 단계 판정과 P9 후보 선택은 보류해야 한다(MUST).

#### Scenario: Ambiguous server evidence

- **WHEN** 시간 일치 외에 같은 요청을 증명할 식별자가 없으면
- **THEN** 조건부 연계로 표시하고 동일 요청의 서버 내부 큐/평가/생성을 확정하지 않는다.
