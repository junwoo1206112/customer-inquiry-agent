# P10 사전 설계

## 잠금·인터뷰 판단

새 `fixtures/datasets_p10/dev.jsonl` 5건(지원 3·정답 HOLD 2)의 LF SHA-256은 `4af30c4f18cbec468e55263510162f3836b1a7f4d91540cd8d6c135eeaa314fd`다. 이전 자료와 ID/template 동일 0, 최대 문자 3-gram 유사도 0.240이며, 같은 버전 코퍼스의 정책 주제 공유·독립 인간 gold 검토 부재를 명시한다. 검색 top1은 지원 질문 8/8에서 정답 섹션을 노출하지만 이 사실로 모델 성공을 보장하지 않는다. 자료와 관측 계약을 실제 모델 결과 전에 커밋한다. P9 holdout 4건은 재실행·튜닝에 사용하지 않는다.

P8.1의 기본 off `MODEL_PHASE_DIAGNOSTICS=1`을 켠 **개발 진단**에서만 `ModelCallResult`에 새 `composition_diagnostic`을 부착한다. 허용 필드는 `schema_version=1`, `stage`의 고정 enum, `question_index`(0~2 또는 null)뿐이다. 단계는 `configuration`, `retrieval_empty`, `retrieval_snapshot`, `inner_timeout`, `inner_missing_content`, `inner_json_parse`, `inner_model_error`, `component_schema`, `question_coverage`, `category_mismatch`, `citation_contract`, `action_contract`, `composition_limits`, `combined_schema`, `complete` 중 하나다. 값이 잘못되면 `unknown`으로 좁혀 저장하되 원문·예외 메시지·프롬프트·URL·비밀·인용을 담지 않는다. 진단 off면 이벤트/평가 행에 해당 필드를 넣지 않는다. 공개 `MODEL_INVALID_JSON`·HOLD 의미는 그대로 둔다.

`compose_question_proposals`는 기존 `ValueError`의 의미를 stage 속성이 있는 제한된 예외로 구분하되 질문/인용 원문은 예외에 넣지 않는다. 하위 Ollama 호출의 `phase_diagnostic.parse_outcome`은 고정 enum으로만 읽어 `inner_missing_content`·`inner_json_parse`를 구분한다. 하위 응답이 모델 내용 JSON은 맞지만 `ModelProposal`에 맞지 않을 때 `component_schema`, 질문 텍스트·index 불일치에는 `question_coverage`, 하위 category 불일치는 `category_mismatch`다. `ModelCallResult`→`PROPOSAL_CREATED.model_attempts[]`→평가 JSONL로 허용 필드만 전파한다. 서버 게이트·승인·도구 코드는 바꾸지 않는다.

검증은 합성 결합 단계별 반례와 허용 목록 직렬화 테스트를 먼저, 실제 `qwen2.5:3b`/digest·seed 42·온도 0·30초 모델 제한·집중 top1/질문별 스키마/정확 인용 후보의 **동일 개발 5건×3회**를 다음에 수행한다. 각 사례의 `PROPOSED`/HOLD 이유와 진단 stage·질문별 gold·승인/인증 POST/DB 티켓·지연·timeout을 원시 manifest/JSONL과 감사로 남긴다. `MODEL_INVALID_JSON`에 stage `unknown`이 남거나 무승인 POST·중복 티켓이 관측되면 원인 판정을 중단한다. 반복이 여러 독립 원인을 보이면 P11 단일 후보를 보류한다. 개발 결과는 P12 승급 자료가 아니다.
