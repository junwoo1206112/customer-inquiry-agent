## ADDED Requirements

### Requirement: MW-01 Optional multi-question read wait is safe and traceable

시스템은 기본 120초 모델 읽기 대기를 유지하고, 명시적으로 켠 경우 서버 복수 질문의 Ollama chat 읽기 대기만 제한해야 한다(SHALL). 제한 도달은 HOLD이며 부분 출력·승인·티켓 POST로 진행하지 않아야 한다(MUST). HTTPX 읽기 제한을 호출 전체의 절대 기한으로 표기해서는 안 된다(MUST).

#### Scenario: Candidate enabled on multiple questions

- **WHEN** 후보가 켜져 있고 서버 질문이 2개 이상이면
- **THEN** chat HTTP 읽기 대기에만 후보 제한을 사용하고 사례·manifest에 실효 제한과 실제 경과를 남긴다.

#### Scenario: Candidate off or single question

- **WHEN** 후보가 꺼져 있거나 질문이 하나이면
- **THEN** 기존 모델 읽기 제한을 사용한다.

#### Scenario: Timeout and partial response

- **WHEN** 모델이 읽기 제한 안에 응답 청크를 제공하지 않으면
- **THEN** `MODEL_TIMEOUT`으로 HOLD하고 부분 출력은 제안에 사용하지 않으며 승인·POST는 0건이다.

### Requirement: MW-02 Independent paired latency evidence

후보의 운영 지연 주장은 새 잠긴 합성 holdout의 동일 코드·모델 짝 run에서 실제 경과·안전·성공 비열화로 검증해야 한다(MUST). 기준 미달 시 기본 off를 유지해야 한다(SHALL).

#### Scenario: Paired run and gate

- **WHEN** 기준선과 후보를 각각 한 번 실행하면
- **THEN** 성공·HOLD·POST·티켓·timeout·60초 초과·p95와 질문 수별 결과를 JSONL에서 재계산하고 사전 기준을 모두 판정한다.
