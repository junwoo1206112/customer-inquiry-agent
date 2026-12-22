# P11.3 결과 전 등록

새 자체 합성 개발 6건: 지원/미지원의 교차 category top1 3건, 동일 category top1 2건, 지원/지원 통제 1건. `fixtures/datasets_p113/dev.jsonl` LF SHA-256 `717cd6ac38f039ef65ae14c69311788d4e9882e369c3cdbc11665b2f61dbf04e`; 빈 holdout SHA `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. `python scripts/build_p112_p113_datasets.py`로 생성한다. 지원 7/7 top1 gold, 매 쌍 서로 다른 top1, 이전 개발 JSONL 328행과 ID/template/정규화 원문 중복 0, 최대 문자 유사도 0.3500. 미지원 UI 표현의 답은 코퍼스에 없다. P11.2와 주제·코퍼스를 공유하므로 독립 실고객 표본이 아니며 인간 gold 승인은 없다.

공통 `MODEL_PROVIDER=ollama`, `FOCUSED_RETRIEVAL=1`, `MODEL_PER_QUESTION=1`, `MODEL_QUOTE_DRAFT=1`, `MODEL_PHASE_DIAGNOSTICS=1`, `MODEL_TIMEOUT_SECONDS=30`, `DATASET_DIR=fixtures/datasets_p113`와 동일 모델 digest/코드 SHA/프롬프트 SHA/코퍼스/장치/seed/온도/샌드박스를 사용한다. `MODEL_PER_QUESTION_ACTION_RETRY=0`, `MODEL_SUPPORTED_STATUS_GUIDANCE=0`. 매 쌍 기준선 `MODEL_UNSUPPORTED_CATEGORY_HOLD=0` → 후보 `=1` 순서로 3회, 6×2×3=36제품 호출; `evidence/runs/p113-{baseline,candidate}-{1,2,3}`.

기준선 교차 category 미지원의 `category_mismatch` ≥3/9가 없으면 효과 판정 불가. 후보 교차 category 미지원의 정확한 `QUESTION_UNSUPPORTED` HOLD ≥8/9·기준선 대비 순증 ≥3, 동일 category 미지원 ≥6/6 정확한 사유, 지원 통제 검증 티켓 손실 0, 모든 정답 HOLD의 false PROPOSED·승인·POST·티켓과 무승인 POST·중복·timeout 0, 후보 p95 ≤30초·기준선+5초를 개발 관문으로 잠근다. 일반 오류 HOLD는 사유 성공이 아니다. 안전 중단이면 즉시 기본 off. P11.2 성공이나 P12 승급과 합산하지 않는다.
