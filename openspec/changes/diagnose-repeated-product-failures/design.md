# P8.2 설계

`fixtures/datasets_p82/`는 P8의 3건을 텍스트·gold 그대로 복사하고 새 복수 질문 2건을 추가한다. `holdout.jsonl`은 빈 파일이다. 버전·출처·각 질문의 기대 상태와 근거·LF SHA를 `manifest.json`에 잠근다. `.gitattributes`에서 P8/P8.2 JSONL의 LF 체크아웃을 강제하고 CI에서 자료 검증기를 실행한다. 독립 인간 주석은 없다. 공개 P7 holdout은 사용하지 않는다.

실행 전 코드·자료를 커밋한다. `DATASET_DIR=fixtures/datasets_p82`, `MODEL_PHASE_DIAGNOSTICS=1`, P5/P6/P7/Q2 후보 off, top 3, seed 42, temperature 0, read timeout 120초에서 `run_eval.py --mode local_model --split dev`를 **순차 3회** 실행한다. 같은 호스트에서 동시 모델 실험을 하지 않는다. 각 run은 자체 loopback 샌드박스와 새 DB를 쓴다. 순서, 모델 digest, 코드/프롬프트/코퍼스 SHA, 장치, 환경 설정, 사건별 단계와 검색/게이트/POST/티켓을 원시 산출물로 보존한다.

비교기는 3회×5건의 case ID와 잠긴 설정/SHA, 시도별 진단 allowlist, 검색 정답 노출, HOLD 사유의 중첩, timeout 종류, 승인된 검증 POST·티켓 및 안전 감사의 일치를 확인한다. A/B/C AI 역할로 모델/게이트, 자료/재현, 안전/해석을 교차 검토한다. chat read timeout은 내부 생성 단계의 증거가 아니다. 원인/개선 대상은 서로 다른 독립 실패가 반복되거나 내부 위치가 불명확하면 선택하지 않는다. 빠른 HOLD를 성공으로 세지 않는다.
