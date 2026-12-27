## ADDED Requirements

### Requirement: P11 research closure is distinct from candidate promotion

P11 결론은 잠긴 여섯 감사 원본의 무결성, 사전 관문, 안전 관문을 함께 대조해야 한다(SHALL). 단일 원인·개발 후보 관문이 충족되지 않으면 연구 진단은 완료로 표시할 수 있어도 제품 개선·기본값 승급·P12 진입으로 표시해서는 안 된다(MUST). 정답 HOLD의 단순 실행 차단과 올바른 미지원 사유를 별도 판정해야 한다(MUST).

#### Scenario: Six audits retain mixed failures

- **WHEN** P11~P11.5의 감사 SHA가 잠금과 같고 각 후보 또는 원인 관문이 실패하며 안전 검사에 위반이 없으면
- **THEN** 재현 가능한 P11 연구 종료 결론은 `candidate_ready=false`, `p12_ready=false`, `quality_improved=false`이고 다음 제품 변경은 별도 OpenSpec으로 설계한다.

#### Scenario: Audit or safety evidence is changed

- **WHEN** 원본 감사가 바뀌거나 빠지거나 안전 검사가 실패하면
- **THEN** 종료 보고 생성은 실패하고 원인·승급 판정을 보류한다.
