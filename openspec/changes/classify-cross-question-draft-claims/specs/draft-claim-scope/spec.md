## ADDED Requirements

### Requirement: DS-01 Classify original sensitive claims by bounded evidence scope

선택된 합성 개발 제품 제안에서 기존 게이트와 동일한 민감 문장 일치 규칙으로 질문별 미지원 문장을 다른 질문의 유효 인용, 참조되지 않은 유효 인용, 어느 유효 인용에도 없는 경우로 구분해야 한다(MUST). 파싱 실패·timeout은 분류 불가로 기록해야 한다(MUST).

#### Scenario: Other question supports the sentence

- **WHEN** 질문 A의 유효 인용에는 없지만 질문 B가 실제 참조한 유효 인용에 같은 민감 문장이 있으면
- **THEN** 질문 A의 해당 문장을 `other_question_support`로 센다.

### Requirement: DS-02 Keep observation separate from safety decision

제품 게이트·제안·검색·승인·도구 기본 동작을 변경해서는 안 된다(MUST). 진단 실행에서는 실제 PASS라도 평가기 자동 승인을 건너뛰어야 한다(MUST). 분류 결과는 가상 답변 성공, 사람 승인 또는 P9 후보로 세어서는 안 된다(MUST).

#### Scenario: Claim has support in another question

- **WHEN** `other_question_support`가 관측되면
- **THEN** 제품 HOLD를 그대로 보존하고 의미적 정답 또는 자동 통과를 주장하지 않는다.

### Requirement: DS-03 Preserve bounded repeat evidence

진단 행은 고정 enum·인덱스·개수만 남기고 문장 원문/해시·인용문·reason message·비밀을 남기지 않아야 한다(MUST). 실행 순서·모델/코드/자료 SHA와 HOLD/승인/POST/티켓 분모를 감사해야 한다(MUST). 중복 인용 출현 횟수와 정답 인용을 보유한 질문 수를 혼동해서는 안 된다(MUST). 독립 실패가 남으면 P9를 보류해야 한다(MUST).

#### Scenario: Unsupported globally

- **WHEN** 민감 문장이 어느 유효 인용에도 없으면
- **THEN** `no_valid_support`로 세고 게이트 완화 후보를 승급하지 않는다.
