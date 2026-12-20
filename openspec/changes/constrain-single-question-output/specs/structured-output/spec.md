## ADDED Requirements

### Requirement: SO-01 Optional schema matches the actual model proposal

시스템은 단일 서버 질문에 대해서만 명시적으로 켠 구조화 응답 후보를 사용해야 한다(SHALL). 스키마는 현재 제안의 실제 필드·인용 참조·티켓 명령과 일치해야 하며(MUST), 출력 이후에도 기존 서버 게이트를 수행해야 한다(MUST).

#### Scenario: Candidate enabled for one question

- **WHEN** `MODEL_STRUCTURED_OUTPUT=1`이고 서버 질문이 정확히 하나이면
- **THEN** Ollama 요청의 `format`은 해당 검색 snapshot의 ref와 질문 index/text를 제한하는 schema이고, 사례 증거에 사용 모드와 schema SHA를 기록한다.

#### Scenario: Other counts and default

- **WHEN** 후보가 꺼져 있거나 질문 수가 하나가 아니면
- **THEN** 기존 JSON 형식을 사용하고 schema 모드로 표시하지 않는다.

#### Scenario: Schema does not grant execution

- **WHEN** schema 응답이라도 적용 불가 인용·초안 불일치·명령 누락·미지원 질문 또는 모델 오류가 있으면
- **THEN** 기존 게이트가 HOLD로 처리하고 승인·티켓 POST는 0건이다. 서버는 초안이나 명령을 보충하지 않는다.

### Requirement: SO-02 Locked paired evidence governs promotion

후보는 기존 공개 holdout과 분리한 새 SHA 잠금 합성 holdout에서 같은 코드·모델 조건의 off/on으로 평가해야 한다(MUST). 승급 조건 하나라도 미달하면 기본 off를 유지해야 한다(SHALL).

#### Scenario: Evaluation and audit

- **WHEN** 기준선·후보를 각각 한 번 평가하면
- **THEN** 검색 snapshot, 출력 모드/스키마 SHA, 모델 인용, 티켓·승인·POST, HOLD, 지연·타임아웃과 단일/복수 질문 분모를 검산해 보고한다.
