# P8.11 스트리밍 JSON 완결 경계 — 사전 중단

[사전 OpenSpec](../openspec/changes/diagnose-streamed-json-completion/)·코드 커밋 `ce3df2e4b00dfd18bbb504dc76dd478e6147ae16` 이후 합성 dev-021·P8.9 검색 후보 입력을 로컬 모델에 한 번 보냈다. [원문 없는 결과](p811-stream-completion.json)의 모델 digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, 자료 SHA `509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53`, 프롬프트 SHA `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, 코퍼스 fingerprint `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`을 확인한다.

`stream:true`·상한 없음·45초 wall/read에서 HTTP 200, 첫 이벤트·내용·`{` 약 3.75초, 4,762 이벤트·6,455문자(공백 829)를 관측했다. **완전 JSON 객체·서버 `done`은 45초 안에 없었다.** `wall_limit`으로 스트림을 닫았다. 출력 원문은 메모리에서만 조립하고 저장하지 않았다.

사전 중단 조건에 따라 같은 가설의 반복과 제품 스트리밍 승급을 중단한다. `stream:false` P8.9 헤더 전 timeout 안에도 이번 `stream:true` 조건에서는 내용 생성이 진행됐다는 범위까지만 말할 수 있다. 두 요청 방식의 시간·제품 품질을 직접 비교하지 않는다. 생성 지연의 내부 원인은 확정되지 않았고 완전 답변·인용·게이트·승인·티켓 성공은 미관측이다.

A(모델/게이트): 빠른 첫 토큰은 완전 JSON이 아니므로 답변 성공이 아니다. B(자료/재현): 단회 진단이며 P8.9와 스트림 모드/제한이 달라 인과 효과 추정은 불가하다. C(안전/인수): 직접 모델 요청은 승인·POST·티켓을 호출하지 않았으며 제품 안전 게이트 통과로 세지 않는다. 이 세 관점은 주 작업자의 점검이고 독립 전문가 심사가 아니다. P9·기본값·D1 실제 배포는 보류한다.

재현: `python scripts/probe_p811_stream_completion.py --output evidence/p811-stream-completion-recheck.json`. `python -m pytest -q tests/test_p811_stream_completion.py`로 완전 객체 판별 반례를 확인한다. 원격 CI는 실제 로컬 모델 호출을 재실행하지 않는다.
