# P8.12 복수 질문 JSON Schema 단회 진단 — 실패

[사전 OpenSpec](../openspec/changes/probe-multi-question-schema/)과 코드 커밋 `0ddd231` 뒤에 합성 dev-021·질문별 검색 `tracking,delay`·기본 프롬프트·로컬 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`를 사용했다. 변경은 `/api/chat`의 `format`을 복수 질문 JSON Schema로 지정한 한 가지다. [원문 없는 결과](p812-multi-schema-triage.json)에는 스키마/자료/코퍼스/프롬프트/코드 SHA를 기록했다.

`stream:false`·출력 상한 없음·45초 read의 **직접 모델 요청 1회**는 약 45.17초 `read_timeout`, HTTP 응답 헤더 미관측, JSON 파싱/선택한 스키마 제약 검산 불가였다. 사전 중단 조건에 따라 반복과 제품 후보 적용을 중단한다. P8.9의 120초 제품 timeout, P8.11의 45초 스트리밍 내용 생성과 조건이 달라 형식 제한의 인과적 영향은 평가할 수 없다. 이 결과로 스키마가 모델 출력을 개선하거나 악화한다고 일반화하지 않는다.

실측 뒤에 진단용 스키마 검산기의 비문자 필드 반례를 고쳤다. 이번 요청은 응답 헤더조차 받지 못해 검산기가 실행되지 않았으며, 기록된 `code_sha`는 **실측 시점**의 코드다. 수정 후 테스트/CI는 별도로 확인한다.

A(모델/게이트): 완전 JSON·인용·초안·명령은 미관측이다. B(자료/재현): 개발 1건·1회이며 스키마 SHA와 동일 모델 digest를 남겼지만 독립 반복은 없다. C(안전/인수): 직접 Ollama 호출은 제품 게이트/승인/샌드박스 티켓 경로를 지나지 않았으므로 안전 성공·티켓 성공 분모가 아니다. 세 관점은 주 작업자 검산이며 독립 전문가 심사가 아니다. P9·기본값·D1 실제 배포는 보류한다.

다음에는 **한 질문당 하나의 짧은 모델 응답을 서버에서 결합하는 방식**을 별도 가설로 설계할 수 있다. 이 경우 질문별 근거·상태와 전체 티켓 명령의 결합, 원문 근거 검증, 초안 검증, 전체 요청 timeout·중복/승인 경계가 새로 필요하다. 이는 설계 후보일 뿐 이번 결과로 효과를 입증하지 않았다.

재현: `python scripts/probe_p812_multi_schema.py --output evidence/p812-multi-schema-recheck.json`. `python -m pytest -q tests/test_p812_multi_schema.py`는 선택한 제약 판별 반례만 검증하고 모델 품질을 증명하지 않는다. [Ollama 문서](https://docs.ollama.com/api/chat)는 `format`에 JSON Schema를 허용한다. 원격 CI는 로컬 모델 평가를 재실행하지 않는다.
