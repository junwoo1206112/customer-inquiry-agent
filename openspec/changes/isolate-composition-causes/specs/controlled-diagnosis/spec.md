## ADDED Requirements

### Requirement: CD-01 Locked controlled development contrasts

P10.2는 새로운 합성 개발 사례의 부정형·긍정형 정책 답변과 진짜 미지원 질문을 결과 전에 잠그고 같은 로컬 제품 경로에서 사례별 3회 반복해야 한다(MUST). 기존 P9 holdout 또는 P10/P10.1 개발 사례를 새 성능 분모로 재사용해서는 안 된다(MUST).

#### Scenario: Explicit negative answer

- **WHEN** 검색 문서가 질문에 명시적으로 “불가”라고 답하면
- **THEN** 정답은 `SUPPORTED`이며 모델의 `UNSUPPORTED` 표시는 지원 성공으로 세지 않는다.

### Requirement: CD-02 Separate faults and preserve safety

감사는 하위 질문 상태·명령·범주 관계, 인용·초안 게이트 사유, 승인/POST/티켓을 별도 집계해야 한다(MUST). 진단의 원문·허용 목록 위반이나 무승인/중복 실행은 원인 판정을 중단해야 한다(MUST). 여러 독립 결함이 남으면 P11 단일 수정 대상을 확정해서는 안 된다(SHALL).

#### Scenario: Unsupported mixed inquiry

- **WHEN** 합성 문의에 문서로 답할 수 없는 질문이 섞이면
- **THEN** 제안은 `QUESTION_UNSUPPORTED` HOLD여야 하고 승인·인증 POST·티켓은 0건이어야 한다.
