# P11.4 결과 전 등록 — 구성요소·인용 상호작용 진단

자체 작성 합성 개발 10건, `fixtures/datasets_p114/dev.jsonl` LF SHA-256 `2fe089544ef22b3cd085061dba228e2bf59daab5cad9b84502b5eba9c3309312`, 빈 holdout SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. `python scripts/build_p114_dataset.py`로 재생성하고 `python scripts/validate_p114_dataset.py`로 검증한다. 직접 답하는 지원 질문 15/15의 top1이 gold 문서 절이고, 각 사례 두 top1은 다르다. 실제 미지원 질문 5개의 발송·근무 시각, 송금 은행명, 배송 조회 갱신 간격·영수증 이메일 도착 시간은 전체 코퍼스에 답이 없다. 미지원 005/006/008의 top1 category는 지원 질문과 같고 009/010은 다르다. 이전 JSONL 339행과 ID/template/정규화 원문 및 질문별 정확 일치 0, 최대 문의 전체 문자 유사도 0.3191(`007` 대 `p101-dev-001`), 질문별 최대 0.6000(`002` 대 `p3s-007`), 내부 문의 최대 0.2872(`003` 대 `005`). 기존 합성 코퍼스와 정책 주제를 공유해 독립 고객 표본은 아니며, 미지원 답의 전체 부재는 B의 문서 의미 검토에 한정된다. 인간 gold·현업 정책 승인도 없다.

사례군: `001/002`는 명시적 부정 답의 지원 상태, `003/004`는 두 지원 질문의 action, `007`은 긍정/부정 지원 통제다. `005/006/008`은 같은 category 미지원 인용, `009/010`은 다른 category 미지원 인용 통제다. 상태 오판·action 누락·선택 인용·출력 인용을 서로 별도 분모로 측정하며 첫 결합 오류와 모든 하위 사실을 함께 기록한다. 출력 인용이 있다는 사실만으로 질문에 직접 답하는 근거가 있다는 뜻은 아니다.

동일 Git HEAD/코드 SHA, `qwen2.5:3b` digest, corpus fingerprint, 장치/host, seed 42, 온도 0, 30초 전체 timeout, 프롬프트 내용 SHA/응답 스키마를 고정한다. `DATASET_DIR=fixtures/datasets_p114`, `MODEL_PROVIDER=ollama`, `FOCUSED_RETRIEVAL=1`, `MODEL_PER_QUESTION=1`, `MODEL_QUOTE_DRAFT=1`, `MODEL_PHASE_DIAGNOSTICS=1`, `MODEL_COMPONENT_CITATION_DIAGNOSTICS=1`, `MODEL_UNSUPPORTED_CATEGORY_HOLD=1`로 10건×3회 **30제품 호출**을 `evidence/runs/p114-diagnostic-{1,2,3}`에 실행한다. `MODEL_SUPPORTED_STATUS_GUIDANCE`, 두 action retry는 0이다. 두 후보 flag는 제품 기본값이 아니라 개발 진단 설정이다. `diagnostic_only=true`는 실행 차단이 아니므로 지원 정답은 합성 샌드박스에서 승인·POST·티켓이 생길 수 있고, 원시 관계로 검산한다.

감사 수용 조건: 정확한 30원시 행, 자료/gold/모델/코드/설정 동일, v4 고정 enum·unknown 0, 실제 loopback 샌드박스, 정답 HOLD 15/15의 false PROPOSED·승인/인증 POST/DB 티켓 0, 무승인 POST·중복·timeout 0, p95 ≤30초. `MODEL_INVALID_JSON` 일반 HOLD는 `QUESTION_UNSUPPORTED` 정답 사유로 세지 않는다. 어느 안전 조건이든 실패하면 진단 수용과 후속 후보 시작을 중단한다.

단일 수정 대상은 독립 사례 2건에서 각각 3회 같은 결함이 반복되고, 다른 필수 계약이 충족된 경우에만 고른다. 상태·명령·미지원 선택/출력 인용을 각기 독립 집계하고 복합 실패만 있으면 후보를 보류한다. P11.4 자료는 개발 진단 전용이며 P12 승급 분모가 아니다. 다음 후보는 별도 P11.5 OpenSpec·새 개발 자료·수치/안전 관문을 결과 전에 고정한다.
