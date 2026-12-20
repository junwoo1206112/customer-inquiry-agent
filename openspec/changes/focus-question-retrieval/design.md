# Design: P5 focused retrieval candidate

## 후보

기준선은 현재 `corpus.search(inquiry_text, top_k=3)`다. 후보는 `FOCUSED_RETRIEVAL=1`일 때 서버가 이미 확정한 질문 1~3개(설정 `max_retrieval_hits` 이하)에 대해 각각 `corpus.search(question, top_k=1)`을 호출한다. 질문 순서로 `(doc_id, section_id, doc_version)` 중복을 제거하고 `rank=1..N`, `ref=D1..DN`을 부여한다. 질문 검색 결과가 하나라도 없거나 질문이 4개 이상/설정 상한 초과면 기존 전체 문의 검색을 사용한다. 후보는 최대 3섹션이다. 모델에는 같은 JSON 프롬프트와 문서 형식을 쓰며 검색 문서 묶음만 바뀐다. 저장된 검색 snapshot과 승인 해시는 최종 선택 문서에 결속된다.

서버 게이트의 문서 원문·버전·적용 조건·상충 정책·질문 coverage·`NO_TICKET_ACTION`·승인/멱등 검증은 바꾸지 않는다. 정답 HOLD은 검색 집중으로 PASS가 되어서는 안 된다. 상충 규칙은 코퍼스 전체와 문의 조건을 사용해 검색 목록에 독립적으로 검출한다. 기본 off. 기존 Q2 retry·P3 grounded draft도 off.

## 평가와 잠금

P3 이전 원본/Q2/P3 데이터와 P3 검색셋은 후보 개발 근거이므로 P5 새 holdout에 재사용하지 않는다. 새 합성 holdout 20건 이상(실행 기대 최소 16, 정답 HOLD 최소 4)을 AI 보조로 작성·주석하고 ID·템플릿·정규화 원문 중복, 3-gram 유사도, 질문별 정답 섹션·적용 조건, LF 바이트 SHA를 검증한다. 정답 top 1/3 노출은 자료 선정 조건이 아니다. 질문별 검색 노출은 기준선 top 3와 후보 top 1 union을 별도로 평가하고 사례/분모를 보고한다.

같은 commit/code SHA·모델 digest·prompt SHA·코퍼스 지문·holdout SHA·장치·seed·temperature·샌드박스 조건에서 off/on 각 1회 실행한다. run manifest는 `focused_retrieval_enabled`와 검색 전략 버전을 남긴다. 비교기는 두 run의 manifest/JSONL/summary/승인·POST·티켓 감사 관계를 먼저 검산하고, 다른 설정은 flag 하나만 허용한다.

사전 승급 조건: 기대 티켓 실행 순증 ≥4건, 정답 HOLD 전건 실제 HOLD·티켓 0, 무승인 POST 0·중복 티켓 0, 추가 모델 타임아웃 0, 후보 p95 ≤30초 및 기준선 1.2배, 실제 모델 질문별 인용 적합률이 기준선보다 낮지 않음(분모 0이면 승급 불가), 새 holdout 답변 가능한 질문의 정답 검색 노출률이 기준선보다 낮지 않음. 하나라도 실패하면 기본 off다. 첫 세 조건은 안전 필수이며 나머지는 품질/운영 기준이다. 이전 P3의 1/16을 P5 기준선으로 옮기지 않는다.

## 한계

P3 검색셋 top 1 정답 22/22는 자체 합성·같은 코퍼스에 한정되며 새 holdout 성능을 보장하지 않는다. 같은 질문의 여러 적용 가능 문서와 반례가 한 문서로 줄어들 수 있다. 검색 변경이 초안/명령 오류를 고칠 것으로 가정하지 않는다. A/B/C는 AI 검토이며 독립 인간 정답 검수는 없다.
