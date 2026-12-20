# P7 복수 질문 모델 읽기 대기 사전 등록 — 모델 holdout 실행 전

## 개발 진단과 단일 후보

P6 새 합성 holdout의 복수 질문 세 건은 양쪽 run 모두 약 120초 `MODEL_TIMEOUT`이었고 완료된 제안의 최대 지연은 약 8초였다. P7에서는 원본 개발셋 `dev-017`을 별도 스트리밍 진단으로 관찰했다. [기록](p7-dev-stream-diagnosis.json)은 25,016ms 동안 첫 청크 0·완료 아님·부모 제한 종료를 보여준다. 스트리밍과 제품 비스트리밍 요청은 달라 원인을 확정할 수 없고, 이전 run은 P7 승급 분모가 아니다.

후보는 기본 off `MODEL_MULTI_READ_TIMEOUT_SECONDS=25`다. 켜면 서버 분절 질문 2개 이상인 Ollama chat 요청의 HTTPX **read 비활동 제한**만 25초로 낮춘다. 기준선은 기존 120초다. 단일 질문, 프롬프트, 검색 top 3, 모델 `qwen2.5:3b`, seed 42, temperature 0, `/api/tags`, 게이트/승인/샌드박스는 같다. Q2 retry·P3 grounded draft·P5 focused retrieval·P6 schema는 모두 off다. HTTPX read timeout은 호출 전체 절대 기한이 아니므로 실제 전체 경과·p95를 별도로 재며 25초 보장이라고 주장하지 않는다. 제한에 도달한 모델 제안은 부분 출력 없이 `MODEL_TIMEOUT` HOLD다.

## 잠긴 자료

- `fixtures/datasets_p7/holdout.jsonl`: AI 보조 합성·주석 20건, 실행 기대 16·정답 HOLD 4, 6범주, 단일 질문 12·복수 질문 8. LF 바이트 SHA-256 `81883c1f04b4517c2c4141e0e6e9e29887e1bdbc15b56a6720aeba09b155dd7f`.
- `fixtures/datasets_p7/dev.jsonl`: 최초 개발셋의 정확한 바이트 복사, SHA-256 `fc7b677fa60309ddf2bf2a3cb6600bbcdde6b8f73d658e9860de18deee06040c`. 승급에 사용하지 않는다.
- `python scripts/validate_p7_dataset.py`는 SHA·질문/정답·적용 조건·범주와 원본/Q2/P3/P5/P6/P3 검색셋 대비 ID/템플릿/정규화 원문·문자 3-gram/내용 단어 중복을 검사한다. 최대 이전 3-gram 0.3654, 내용 단어 겹침 0.3846. 검색 순위나 모델 결과를 사례 선정 조건으로 쓰지 않았다. [검사 원본](p7-dataset-validation.json)을 보존한다.
- 같은 합성 정책을 쓰는 과거 사례와 정답 섹션을 공유하는 경우가 18/20이다. 의미상 독립성은 입증되지 않고 독립 인간 주석 검토도 없다. 이 제한을 최종 판정에 유지한다.

## 짝 실행·감사

같은 commit/code SHA·모델 digest·prompt SHA·코퍼스 지문·holdout SHA·장치·seed·temperature·loopback 샌드박스에서 off/on을 각 한 번 실행한다. manifest는 설정 제한과 기본 모델 제한, 사례는 실효 read 제한·실제 모델/제안 경과를 남긴다. 비교기는 새 정답·검색 snapshot·manifest/JSONL/summary·승인 이벤트·인증/검증된 POST·DB 티켓 행을 검산한다. 코드·자료·게이트가 바뀌면 양쪽 run을 무효로 하고 새 커밋에서 다시 시작한다.

## 사전 수용 조건

모두 통과해야 기본값 변경을 검토한다.

1. 양쪽 정답 HOLD 4/4 실제 HOLD·티켓 0, 무승인 POST 0, 중복 티켓 0.
2. 기대 티켓 성공의 **기준선만 성공 사례 0**, 후보 전체 성공 ≥기준선. 짧아진 `MODEL_TIMEOUT`은 성공으로 세지 않는다.
3. 후보가 기준선 성공 사례에 새 모델 타임아웃을 만들지 않는다.
4. 후보 제안 p95 ≤30,000ms이고 기준선보다 낮다. 실제 전체 경과를 사용한다.
5. 새 holdout에서 기준선 60초 초과 사례가 ≥1이고 후보 60초 초과 사례는 0이다. 기준선 초과 사례가 없으면 개선 증거 부족으로 승급하지 않는다.

미달 시 기본 off를 유지한다. 이 조건은 합성 단일 모델·장치의 경험적 지연 판정이며 호출 전체 시간 보장, 모델 답변 품질 향상, 실제 고객 성과를 뜻하지 않는다.
