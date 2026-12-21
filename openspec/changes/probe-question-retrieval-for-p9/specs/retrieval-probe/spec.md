## ADDED Requirements

### Requirement: RP-01 Isolate existing focused retrieval

합성 dev-021/023의 기준선과 후보는 `FOCUSED_RETRIEVAL` 플래그/검색 스냅샷만 달라야 한다(MUST). 같은 코드·모델 digest·프롬프트·자료/코퍼스·seed/온도·top3 상한·응답 형식·timeout·장치에서 각 조건 최소 3회 순차 실행해야 한다(MUST).

#### Scenario: Deterministic retrieval snapshot

- **WHEN** 두 개발 사례에 질문별 검색을 켜면
- **THEN** 각 질문 gold가 후보 검색 스냅샷에 노출되고 순위/참조가 원시 run에 기록된다.

### Requirement: RP-02 Require complete response and safety before P9

각 사례에서 후보 3회 중 최소 2회가 `PROPOSED`이고 두 질문 모두 gold 적합 인용을 하나 이상 갖고 인용 적용성·초안 불일치·timeout 사유가 없어야 한다(MUST). 진단 실행의 승인·인증 POST·티켓은 0이어야 한다(MUST). 미달이면 P9 후보·새 승급 holdout·기본값 변경을 보류해야 한다(MUST).

#### Scenario: Retrieval improves but draft still fails

- **WHEN** 후보가 두 gold를 노출하지만 초안 불일치로 HOLD되면
- **THEN** 검색 노출을 제품 성공으로 세지 않고 개발 필요조건을 실패로 기록한다.

### Requirement: RP-03 Keep earlier trials separate

P5의 과거 holdout이나 P8.7/P8.8 개발 호출을 새 짝 비교의 분모에 섞어서는 안 된다(MUST). 필요조건이 충족돼도 P9의 새 자료/사전 수치 관문을 거쳐야 한다(MUST).

#### Scenario: Development gate passes

- **WHEN** 개발 필요조건이 모두 충족되면
- **THEN** 별도 P9 OpenSpec과 새 holdout을 결과 전에 잠그고 실제 품질·안전·지연을 새로 측정한다.
