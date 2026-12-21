# P8.10 출력 상한 단회 진단 — 중단

[사전 OpenSpec](../openspec/changes/probe-bounded-generation/)·스크립트를 커밋 `5494082`에 고정한 뒤 합성 dev-021, P8.9 질문별 검색 `tracking,delay`, 같은 기본 프롬프트·JSON 형식·`qwen2.5:3b`·seed 42·온도 0·context 4096으로 로컬 `/api/chat` 1회를 호출했다. 변경값은 Ollama 출력 상한 `num_predict=768`이다. [원문 없는 결과](p810-bounded-generation-triage.json)에 45초 read 제한, HTTP 200·응답 11,556.82ms·`done_reason=length`·`eval_count=768`·완전 JSON 파싱 실패를 기록했다. 원문 출력은 저장하지 않았다. 동일 모델 digest는 직전 P8.9 manifest에서 확인했으나 이 단회 스크립트는 자체 digest 조회를 하지 않았으므로 정확한 동일 digest를 이 호출만으로 증명하지 못한다.

**사전 중단 판정:** 45초 안에 완전 JSON이 나오지 않아 P8.10 반복을 중단한다. 출력 상한은 헤더 전 지연의 가능한 단서지만 이 응답은 제품 제안이 아니고, `length` 종료는 답변·인용·안전을 평가할 수 있는 상태가 아니다. P8.9의 120초 제품 호출과 이번 45초 직접 호출은 시간 제한·호출 경로가 달라 인과적 속도 비교가 아니다. timeout의 내부 원인도 확정하지 않는다. 응답 상태 200이므로 결과 JSON의 `transport_or_parse`는 **모델 JSON 파싱 실패**를 뜻하며, 진단 필드 명칭이 두 실패를 합친 한계가 있다.

A(모델·게이트): 빠른 헤더가 완전 초안이나 게이트 통과를 뜻하지 않는다. B(자료·재현): 1호출·동일 digest 미검증·다른 read 제한이라 재현성과 효과 크기 판정 불가. C(안전·인수): 직접 `/api/chat` 호출은 승인·티켓 API를 호출하지 않았고, 이를 제품 안전 게이트 통과로 세지 않는다. 이 검산은 주 작업자의 세 관점이며 병렬 하위 에이전트는 사용 한도로 실행되지 않았다.

P9 후보·새 승급 holdout·기본값 변경은 보류한다. 다음 실험은 **종료한 단회 가설과 구분하여** 출력 완결성과 모델 내부 생성 진행을 원문 없이 판별하는 사전 계약이 필요하다. 예를 들면 스트리밍 첫/마지막 청크 시각과 완결 여부를 분리하되, 기존 `stream:false` 제품과 직접 속도 비교하지 않아야 한다. 이 제안은 아직 구현·승급 근거가 아니다.

재현: `python scripts/probe_p810_generation_bound.py` (로컬 Ollama 설치·기동 필요). 스크립트는 고정 출력 경로를 사용하므로 기존 JSON을 먼저 보관해야 한다. 로컬 OpenSpec 구조 검증과 [Actions 50874753729](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50874753729)의 Python·Compose·OpenSpec strict가 통과했다. CI는 로컬 Ollama 호출을 재실행하지 않는다.
