## ADDED Requirements

### Requirement: Residual model errors are classified only to the observed diagnostic boundary

보존된 P14.1 run의 잔여 오류를 보고할 때 시스템 문서는 사례별 결합 단계·질문 인덱스·수리 결과를 기록해야 한다(SHALL). 모델 원시 응답이 보존되지 않은 경우 내부 모델 원인을 확정한 것으로 표현해서는 안 된다(MUST NOT).

#### Scenario: Paired repeated failures

- **WHEN** 기준선·후보 각 2회의 동일 사례 실패를 비교하면
- **THEN** 사례 수와 반복 관측 수를 분리하고, 후보의 `repair_invalid`를 성공으로 세지 않는다.
