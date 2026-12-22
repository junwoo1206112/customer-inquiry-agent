# P11.2 결과 전 등록

새 자체 합성 개발 5건, 지원/지원 3건과 지원/실제 미지원 2건. `fixtures/datasets_p112/dev.jsonl` LF SHA-256 `24acf5f947c17c64e961cecc46240ac35f0b94ebd59d5764a93abf348faebe06`; 빈 holdout SHA `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. `python scripts/build_p112_p113_datasets.py`로 생성한다. 지원 질문 8/8 top1 gold, 매 쌍 서로 다른 top1, 이전 개발 JSONL 328행과 ID/template/정규화 원문 중복 0, 최대 문자 유사도 0.2581. 미지원의 화면 버튼 색·글자 크기 답은 코퍼스에 없다. 자체 작성 AI gold이며 인간·현업 승인 자료가 아니다.

공통 `MODEL_PROVIDER=ollama`, `FOCUSED_RETRIEVAL=1`, `MODEL_PER_QUESTION=1`, `MODEL_QUOTE_DRAFT=1`, `MODEL_PHASE_DIAGNOSTICS=1`, `MODEL_TIMEOUT_SECONDS=30`, `DATASET_DIR=fixtures/datasets_p112`와 동일 모델 digest/코드 SHA/코퍼스/장치/seed/온도/샌드박스를 사용한다. `MODEL_PER_QUESTION_ACTION_RETRY=0`, `MODEL_UNSUPPORTED_CATEGORY_HOLD=0`. 매 쌍 기준선 `MODEL_SUPPORTED_STATUS_GUIDANCE=0` → 후보 `=1` 순서로 3회, 5×2×3=30제품 호출; `evidence/runs/p112-{baseline,candidate}-{1,2,3}`. 진단 표지는 합성 지원 문의 자동 승인·샌드박스 POST를 막지 않는다.

기준선 지원 질문의 `UNSUPPORTED` 오판 ≥3/9이 없으면 효과 판정 불가. 후보의 목표 지원 질문 상태 ≥8/9, 검증 티켓 ≥6/9·순증 ≥3·짝 기준 성공 손실 0, 정답 HOLD 6/6 `QUESTION_UNSUPPORTED`와 승인·POST·티켓 0, false PROPOSED·무승인 POST·중복·timeout 0, 후보 p95 ≤30초·기준선+5초를 개발 관문으로 잠근다. 미지원의 일반 오류 HOLD는 정확한 사유로 세지 않는다. 안전 중단이면 즉시 기본 off. 통과해도 P12 새 holdout 전 승급하지 않는다.
