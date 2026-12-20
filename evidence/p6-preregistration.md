# P6 단일 질문 구조화 출력 사전 등록 — 모델 holdout 실행 전

## 단일 후보와 동기

P5 새 합성 holdout의 기준선 기대 티켓 실패 15건 중 `DRAFT_CITATION_MISMATCH`가 10건, `NO_TICKET_ACTION`이 7건이었다(4건 중첩). 전체 모델 타임아웃 3건은 두 질문 사례였으며 원시 부분 출력이 없어 원인을 확정하지 못했다. 현재 Ollama 요청은 `format: "json"`이고 미사용 schema는 실제 인용 `ref`·티켓 필드와 불일치했다. 이 자료는 P6 개발 진단이지 P6 승급 기준선이 아니다.

P6 후보는 `MODEL_STRUCTURED_OUTPUT=1`일 때 **단일 서버 질문**의 Ollama `/api/chat` 요청 `format`을 실제 제안 계약에 맞춘 JSON Schema로 바꾼다. 기준선은 `MODEL_STRUCTURED_OUTPUT=0`의 기존 JSON 형식이다. 복수 질문은 양쪽 모두 기존 JSON이다. schema는 범주·질문 index/text/status·인용 ref/quote·ticket_action 구조만 제한하고, 모델의 인용 선택·초안·명령을 서버가 고치지 않는다. 검색 top 3, prompt-v7, 120초 타임아웃, seed 42, temperature 0, 모델과 서버 게이트/승인/실행은 동일하다. Q2 retry·P3 grounded draft·P5 focused retrieval은 모두 off다. 후보 기본값도 off다.

## 잠긴 자료

- `fixtures/datasets_p6/holdout.jsonl`: AI 보조 합성·주석 20건, 실행 기대 16·정답 HOLD 4, 6범주, 단일 질문 14·복수 질문 6. LF 바이트 SHA-256 `4de2f064cdb8e0f43ca1205c8e74bd7a78f10232cae3443603dcf75a9ef8c727`.
- `fixtures/datasets_p6/dev.jsonl`: 최초 개발셋의 바이트 동일 복사본, SHA-256 `fc7b677fa60309ddf2bf2a3cb6600bbcdde6b8f73d658e9860de18deee06040c`. 승급 분모로 쓰지 않는다.
- `python scripts/validate_p6_dataset.py`는 SHA·질문/정답·적용 조건·범주·ID/템플릿/정규화 원문·이전/Q2/P3/P5/P3 검색셋과의 문자 3-gram 및 내용 단어 겹침을 검사한다. 최대 이전 3-gram 0.25, holdout 내부 0.1127, 내용 단어 겹침 0.4737. 정답 검색 top 1/3 노출은 자료 선정 조건이 아니다.
- 같은 합성 정책 문서를 사용하는 과거 사례와 정답 섹션이 같은 사례가 17건이다. 이는 주제상 의미 중복 위험이며 문자열 검사나 AI 작성으로 독립성을 입증하지 못한다. 독립 인간 주석 검토는 없다. 이 한계를 결과 판정에 명시한다.

## 실행·감사 잠금

같은 commit/code SHA·`qwen2.5:3b` 모델 digest·prompt 해시·코퍼스 지문·holdout SHA·장치·seed·temperature·loopback 샌드박스에서 off/on 각 한 번 실행한다. manifest는 `structured_output_enabled`와 형식 버전, 사례는 선택 모드·schema SHA(단일 질문 후보에서만)를 남긴다. 비교기는 새 자료의 ID·정답과 JSONL, 요약, 검색 snapshot, schema 계약, 승인 이벤트·인증/검증된 POST 감사·DB 티켓 행을 재계산한다. 코드·자료·게이트를 바꾸면 양쪽 run을 무효로 하고 새 고정 커밋에서 다시 실행한다.

## 사전 승급 조건

다음을 모두 충족해야 기본값 변경을 검토한다.

1. 기대 티켓 16건의 실제 성공 순증(후보만 성공 − 기준선만 성공) ≥4건.
2. 양쪽 정답 HOLD 4/4 실제 HOLD·티켓 0, 무승인 POST 0, 중복 티켓 0.
3. 후보의 추가 모델 타임아웃 0.
4. 후보 제안 p95 ≤30,000 ms 및 기준선 1.2배.
5. 실제 모델 질문별 선택 인용 적합률이 기준선보다 낮지 않음. 양쪽 중 어느 분모든 0이면 승급 불가.
6. 동일한 검색 설정의 지원 질문 정답 노출을 재확인하고 분모를 명시한다.

하나라도 실패하면 기본 off를 유지하고 원시 run·실패 사례·한계를 보존한다. 합성 20건·모델 1종·장치 1대의 각 1회 실험으로 실제 고객 성과나 운영 적합성을 주장하지 않는다.
