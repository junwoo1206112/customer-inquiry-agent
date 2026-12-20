# Design: P6 structured output candidate

## 응답 경계

`MODEL_STRUCTURED_OUTPUT` 기본값은 false다. true이고 서버 질문 수가 1일 때만 `build_response_schema(questions,hits)`를 Ollama `format`에 넣는다. 스키마는 실제 게이트의 `category`, `questions[{index,text,status,citation_ids}]`, `citations[{id,ref,quote}]`, `draft`, `ticket_action`(null 또는 `command,category,summary`)과 일치한다. 허용 `ref`는 해당 검색 snapshot의 `D1..DN`이다. 단일 질문 index는 0이고 text는 서버 분절 질문 그대로 고정한다. `additionalProperties=false`로 불필요한 필드를 막는다. 검색이 없으면 citations는 빈 배열만 허용한다. schema JSON 자체의 SHA와 실제 선택 모드(`json`/`schema-v1`)를 사례·manifest에 기록한다.

복수 질문과 질문이 없는 입력에서는 기존 JSON 형식을 사용한다. 기존 프롬프트·모델·검색 top 3·120초 타임아웃·seed·temperature·Q2 재제안 off·P3 grounded draft off는 동일하게 유지한다. Ollama가 schema를 거절하거나 잘못된 출력을 반환하면 기존 모델 오류/게이트 HOLD로 처리한다. 스키마가 모델에게 적용 가능한 인용·사실·명령 판단을 맡기는 위험은 기존 인용 원문·적용 조건·초안·질문 coverage·승인 검사를 계속 수행해 제한한다. `NO_TICKET_ACTION`을 서버가 자동 보충하지 않는다.

## 평가 잠금

새 합성 holdout 20건(실행 기대 16, 정답 HOLD 4)을 원본/Q2/P3/P5와 ID·템플릿·정규화 원문·3-gram/의미 중복 관점에서 분리한다. 6범주, 단일 질문 정상·부정 조건·미지원·상충·지시 삽입과 복수 질문을 포함하며 질문별 정답 섹션과 적용 조건, LF SHA를 결과 전에 잠근다. 검색 top 1/3 정답 노출은 사례 포함 조건으로 쓰지 않는다. 단일 질문과 복수 질문의 결과를 따로 보고한다.

같은 commit/code SHA·모델 digest·prompt SHA·코퍼스·holdout SHA·장치·seed 42·temperature 0·샌드박스 조건에서 off/on 각각 1회 평가한다. manifest/JSONL/summary와 승인·POST·티켓 감사를 재검산하고 후보의 사례별 실제 schema 사용 여부와 schema SHA를 확인한다. 잠금 조건 중 flag/format만 다르다. 코드·자료·게이트가 바뀌면 양쪽 run을 다시 실행한다.

사전 승급 조건: 기대 티켓 성공 순증 ≥4/16, 양쪽 정답 HOLD 4/4 실제 HOLD·티켓 0, 무승인 POST·중복 티켓 0, 추가 모델 타임아웃 0, 후보 제안 p95 ≤30초 및 기준선 1.2배, 실제 모델의 질문별 인용 적합률 비열화(분모 0이면 승급 불가). 새 holdout의 검색 노출도 동일 검색 설정에서 재확인한다. 어느 하나라도 미달하면 기본 off를 유지한다. P5 수치를 P6 기준선으로 옮기지 않는다.

AI 보조 합성 주석과 단일 모델·장치 1회 run은 실제 고객 성과를 증명하지 않는다. A/B/C는 AI 검토이며 독립 인간 검수는 없다.
