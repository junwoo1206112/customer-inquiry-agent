## ADDED Requirements

### Requirement: P8 development diagnosis is source locked

진단 도구는 합성 개발용 사례의 명시적 선택과 반복을 허용하되, 존재하지 않는 ID·중복 선택·holdout 선택을 거부해야 한다(MUST). 선택 사례·전체 자료 SHA·모델 및 코드 출처를 기록하고 이전 공개 holdout을 P9 승급 자료로 바꾸어서는 안 된다(MUST).

#### Scenario: Selected development cases

- **WHEN** 작업자가 검증된 개발 사례 ID로 부분 평가를 실행하면
- **THEN** 선택 사례에만 기존 안전 게이트·승인·샌드박스 감사가 적용되고 원시 행과 요약의 분모가 일치한다.

### Requirement: P8 separate model and pipeline observations

모델 스트리밍 첫 출력/완료 계측은 제품 비스트리밍 성공과 구분해야 한다(MUST). 진단 산출물은 프롬프트·모델 원문·비밀을 저장하지 않고 사례 ID, 시간, 통계, 오류 코드, 질문·검색·게이트 원인만 보존해야 한다(MUST). 타임아웃 HOLD는 티켓 성공으로 세지 않아야 한다(MUST).

#### Scenario: Stalled multi-question call

- **WHEN** 제한 시간 동안 첫 스트리밍 청크가 없고 제품 제안은 MODEL_TIMEOUT HOLD이면
- **THEN** 각각의 요청 방식과 제한 시간을 별도 기록하고 생성 정체의 원인은 반복과 추가 근거 없이 확정하지 않는다.
