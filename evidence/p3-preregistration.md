# P3 후보·데이터 사전 고정 — 모델 holdout 실행 전

목표: 초안의 `DRAFT_CITATION_MISMATCH`를 줄일 수 있는지 검증한다. 개발 진단의 출처는 `evidence/runs/p2-local-dev-audit/`이다. 기대 실행 16건 중 실패 13, 중복 사유로 초안 근거 불일치 8·명령 누락 6. 검색 노출은 그 개발셋에서 18/18이지만 별도 검색 일반화 지표가 아니다.

## 잠긴 자료

- 새 holdout: `fixtures/datasets_p3/holdout.jsonl` 20건(실행 기대 16, 정답 HOLD 4), LF 바이트 SHA-256 `d06cc1e9614072299dc0ef1795d7450e26bca5c91e2a379e7d0253e62af38d7d`. 개발셋은 원본 dev 20건의 정확한 복사본, SHA-256 `fc7b677fa60309ddf2bf2a3cb6600bbcdde6b8f73d658e9860de18deee06040c`. `python scripts/validate_p3_dataset.py`가 이전/Q2 사례의 ID·템플릿·원문·3-gram 중복을 확인한다. 최대 이전 유사도 0.3548. 정답의 top 3 노출은 데이터 조건이 아니다.
- 질문별 검색셋: `fixtures/datasets_p3_search/questions.jsonl` 25문항, SHA-256 `95310d15ea7442ca716f0808a3397993d284b80fb515f67966bc77698e00faa2`. 검색 결과를 정답 주석의 포함 조건으로 쓰지 않는다. 모델 선택 인용과 검색 후보 적합성을 다른 지표로 보고한다.
- 두 셋 모두 단일 AI 보조 작성·주석 합성 자료이며 독립 인간 검토가 없다. 문자열 유사도 검사는 의미상 재서술 누출을 완전히 배제하지 못한다.

## 후보와 실행 계약

- 기준선: `MODEL_GROUNDED_DRAFT=0`, `MODEL_ACTION_RETRY=0`, `qwen2.5:3b`, prompt-v7.
- 후보: `MODEL_GROUNDED_DRAFT=1`, `MODEL_ACTION_RETRY=0`, 동일 모델. 인용의 완전 문장을 초안에 그대로 사용하도록 지시하는 `grounded-draft-v1` 프롬프트만 추가한다. 서버 게이트·승인·HTTP 도구는 동일하다.
- 오염 방지: 같은 커밋/`code_sha`·모델 digest·코퍼스 지문·새 holdout SHA·장치·temperature 0·seed 42·샌드박스 조건에서 기준선→후보 각 1회 실행한다. 두 실행 사이 코드·데이터를 수정하지 않는다. P2/Q2 holdout은 후보 선택에 재사용하지 않는다.
- 승급 게이트: 기대 티켓 성공 순증 ≥4건, 정답 HOLD 4/4 실제 HOLD·티켓 0, 양쪽 무승인 POST 0·중복 티켓 0, 후보 추가 모델 타임아웃 0, 후보 제안 p95 ≤30,000 ms 및 기준선 1.2배. 모두 충족해야 기본값 변경을 검토한다. 하나라도 실패하면 기본 off를 유지하고 결과를 수정하지 않는다.
- 지표: 실제 모델이 질문별로 선택한 인용 중 정답·적용 가능 인용 수/선택 인용 수. 검색셋의 recall@3은 답변 가능한 질문 중 정답 섹션이 top 3에 있는 질문 수/답변 가능한 질문 수. top 3 전체의 정답 섹션 비율은 별도 `retrieval_candidate_appropriateness`다.

실행 후에는 manifest·JSONL·summary 검산과 안전 감사 행을 확인하고, 점수·실패 사례·제한을 별도 결과 문서에 보존한다. 사전 조건을 결과를 본 뒤 수정하지 않는다.

환경 수정 기록: 첫 고정 커밋 `e0e9845`의 Windows 작업 트리에서 새 holdout만 CRLF였고, Git/원격 체크아웃은 LF여서 원격 SHA 검사가 실패했다. 줄바꿈 외 문항·정답은 변경하지 않고 LF를 고정했다. 그 커밋의 두 로컬 실행은 최종 판정에서 제외하고, 수정된 동일 커밋에서 기준선·후보를 모두 새로 한 번씩 실행한다. 승급 게이트는 유지한다.
