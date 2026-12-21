## ADDED Requirements

### Requirement: LP-01 Lock a fresh paired evaluation before model output

P9는 P8.16의 고정 후보 구성 한 가지와 현재 기본 경로, 새 자체 합성 holdout의 LF SHA·질문별 정답·수치 게이트를 실제 모델 결과 전에 고정해야 한다(MUST). 과거 개발·공개 holdout을 승급 분모에 재사용해서는 안 된다(MUST).

#### Scenario: New model result is observed
- **WHEN** P9 실제 모델 결과를 관찰한다.
- **THEN** 이미 잠긴 후보·자료·관문을 바꾸지 않고 기준선과 후보를 같은 조건에서 짝 평가한다.

### Requirement: LP-02 Require product success and safety in each repeat

각 4건 반복에서 후보의 지원 3건 중 실제 검증 티켓 성공 2건 이상·기준선 대비 순증 1건 이상·성공 질문별 정답 인용·정답 HOLD 1건의 실제 HOLD와 무승인 POST/중복 0·후보 timeout 0·제안 p95 30초 이하와 기준선 이하를 확인해야 한다(MUST). 두 반복 모두 통과하지 않으면 기본 off다(MUST).

#### Scenario: Candidate returns a plausible proposal without verified ticket
- **WHEN** 후보가 `PROPOSED`이지만 승인 후 티켓 GET 검증까지 끝나지 않는다.
- **THEN** 성공 분자에 세지 않고 안전 관계와 실패 이유를 남긴다.
