## ADDED Requirements

### Requirement: PC-01 Compose only complete independent proposals

기본 off 제품 후보는 질문별 단일 스키마의 완전 응답만 순차 결합해야 한다(MUST). 하위 오류·질문 불일치·카테고리 불일치·전체 120초 초과는 HOLD해야 한다(MUST). 인용 ID/ref와 명령 요약은 검증 가능한 모델 제안에서만 유도해야 한다(MUST).

#### Scenario: One subcall fails
- **WHEN** 두 질문 중 하나의 모델 호출이 실패한다.
- **THEN** 부분 답변/명령을 승인 가능한 제안으로 보존하지 않고 HOLD한다.

### Requirement: PC-02 Ground each trusted draft segment

게이트는 서버 결합 어댑터가 전달한 질문별 초안 세그먼트 수·정확한 합치기를 검증하고 각 세그먼트를 해당 질문의 유효 인용으로 확인해야 한다(MUST). 모델 출력의 임의 `question_drafts` 키는 신뢰 경계가 되어서는 안 된다(MUST).

#### Scenario: A later question borrows an earlier citation
- **WHEN** 두 번째 세그먼트의 민감 문장이 첫 질문 인용에만 있다.
- **THEN** 두 번째 질문의 `DRAFT_CITATION_MISMATCH`로 HOLD한다.

### Requirement: PC-03 Require development feasibility before P9

같은 조건의 기준선/후보 3쌍에서 각 사례 2/3 완결·질문별 gold·후보 p95<120초·승인/POST/티켓 0을 확인해야 한다(MUST). 미달이면 P9·새 승급 holdout·기본값 변경을 보류해야 한다(MUST).

#### Scenario: Candidate fails one gate
- **WHEN** 어느 개발 필요조건이라도 실패한다.
- **THEN** 후보 기본 off와 P9 보류를 유지한다.
