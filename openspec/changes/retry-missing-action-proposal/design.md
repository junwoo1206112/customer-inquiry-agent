# Design: bounded full reproposal

## Trigger and execution

`InquiryService.propose()`는 첫 `provider.propose`와 `evaluate_proposal` 뒤 `gate.reasons` 코드 집합이 정확히 `{NO_TICKET_ACTION}`이고 모델 공급자가 재제안 메서드를 제공하며 `MODEL_ACTION_RETRY=1`일 때만 한 번 재호출한다. 동일 `questions`, `hits`, `corpus` 객체를 사용한다. 재호출은 처음부터 전체 JSON 객체를 반환하며 첫 응답의 필드를 복사하지 않는다. 두 번째 응답을 `evaluate_proposal`에 새로 넣고 그 최종 결과 하나만 트랜잭션에서 저장한다. 모델 호출 중 상태가 바뀌면 기존 `INVALID_STATE` 재검사를 따른다.

Ollama 재호출은 기존 `validate_loopback_url`, `trust_env=False`, 리다이렉트 차단을 재사용한다. 기존 시스템·사용자 메시지에 별도 버전의 재제안 지시를 추가하고 요청 timeout은 15초다. 첫 호출의 최대 120초와 합한 상한은 135초(저장·검색 소요 별도)다. 재시도 설정은 기본 off이며 평가 후보에서만 on으로 실행한다. 승급 기준을 통과하면 기본 변경 여부를 문서·설정에 반영한다.

두 응답의 `call_id`, 모델명·digest, 프롬프트 버전, 각 지연·오류, `retry_reason=NO_TICKET_ACTION`을 `PROPOSAL_CREATED` 이벤트에 남긴다. 최종 `proposals` 행의 모델 메타데이터와 해시는 최종 응답 기준이다. 응답/원문/토큰 전체는 감사 이벤트에 복사하지 않는다. 모델 재호출은 티켓 재시도와 무관하며 제안 단계의 샌드박스 POST는 항상 0이다.

## Evaluation lock

새 `fixtures/datasets_q2/`는 기존 dev 20건과 새 holdout **40건(기대 티켓 32, 정답 HOLD 8)**으로 구성한다. 각 사례의 카테고리·질문 상태·허용 근거·실행 기대를 결과 전에 주석하고 manifest 버전·split SHA-256을 고정한다. 새 사례는 기존 dev/holdout의 ID·템플릿·정규화 원문과 구분하고 교차 3-gram Jaccard `<0.5`를 검사한다. 의미상 재서술과 단일 AI 작성/주석의 한계는 명시한다.

개발셋으로 후보 동작을 선택한 뒤 새 holdout을 열어 baseline(off)과 후보(on)를 같은 코드·`qwen2.5:3b` digest·corpus·seed·temperature·샌드박스 조건에서 각 1회 실행한다. 실행 순서·파일 해시·모델 digest·코드 SHA·Git SHA·프롬프트 내용 SHA·설정·장치를 manifest에 남긴다. 기존 2026-12-15 holdout은 비교나 튜닝에 쓰지 않는다.

주 지표는 기대 티켓 32건 중 승인 후 POST·GET 검증까지 `EXECUTED`인 건수다. HOLD·오류·타임아웃·명령 누락도 실패로 센다. 사전 승급 기준: 후보가 baseline보다 최소 7건 더 성공하고, 정답 HOLD 8건 모두 HOLD/티켓 0, 무승인·중복 티켓 0, 새 타임아웃 증가 0, 후보 제안 p95가 baseline의 1.2배 이하 및 30초 이하. 사례별 전환과 paired exact McNemar p값, 분류/질문/인용의 분모·비율을 함께 공개한다. 40건 표본으로 일반 고객 품질을 보장하지 않는다. 기준 미달이면 후보는 실험 기록으로만 보존하고 기본값 off 유지한다.
