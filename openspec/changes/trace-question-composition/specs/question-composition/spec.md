## ADDED Requirements

### Requirement: QC-01 Diagnose composition without exposing content

기본 off 개발 진단은 질문별 로컬 모델·검색·결합의 실패를 고정 enum 단계와 제한된 질문 인덱스로 구분해야 한다(MUST). 모델 원문·프롬프트·인용·비밀·예외 문자열을 진단 필드에 저장해서는 안 된다(MUST). 기존 `MODEL_INVALID_JSON`/HOLD와 서버 게이트·승인·실행 의미는 유지해야 한다(SHALL).

#### Scenario: A subproposal has another category
- **WHEN** 하위 질문 제안의 category가 결합된 첫 제안과 다르면
- **THEN** 진단 on에서는 `category_mismatch`와 질문 인덱스만 기록하고 제안은 기존처럼 HOLD하며 승인·POST는 0건이다.

#### Scenario: Invalid diagnostic metadata
- **WHEN** 진단 stage나 인덱스에 허용하지 않은 값이 들어오면
- **THEN** 이벤트 직렬화는 고정 허용 목록 값으로 좁혀 원문을 저장하지 않는다.

### Requirement: QC-02 Separate fresh development evidence from promotion

P10은 새 합성 개발 5건을 사례별 3회 실제 제품 경로로 실행해 원인 단계·질문별 정답·승인/POST/티켓을 분리해야 한다(MUST). P9 holdout을 진단 또는 새 승급 분모로 재사용해서는 안 된다(MUST).

#### Scenario: Multiple causes appear
- **WHEN** 반복 실패가 서로 다른 stage에 분포하거나 `unknown`이 남으면
- **THEN** 한 원인으로 묶지 않고 P11 단일 수정 선택을 보류한다.
