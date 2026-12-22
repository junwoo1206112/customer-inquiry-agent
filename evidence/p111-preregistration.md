# P11.1 결과 전 등록

## 자료와 통제

새 합성 개발 8건, `fixtures/datasets_p111/dev.jsonl` LF SHA-256 `54e965d243e834c3ffff9f866496cfb8245dc339b4adc23929a8bf4beac0b68c`; 빈 holdout SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. `python scripts/build_p111_dataset.py`로 재생성한다. 지원/지원 4건, 지원/실제 미지원 4건이다. 지원 12질문의 top1이 gold 섹션과 일치하고 모든 쌍의 top1이 서로 다르며, 미지원 질문의 답은 코퍼스 전체에 없다. `005~007`의 미지원 top1은 지원 질문과 같은 category, `008`은 다른 category다. 미지원 top1이 존재해도 답변 가능함을 뜻하지 않는다.

과거 평가 JSONL 320행(검색 질문셋 포함)과 ID·template·정규화 원문 일치 0. 공식 `app.evaluate._lexical_similarity` 최대 과거 유사도 0.2268 (`p111-dev-003` 대 `p101-dev-001`), 새 자료 내부 최대 0.7027 (`007` 대 `008`)는 미지원 질문의 top1 category만 달리한 의도적 통제 쌍이다. 주제·코퍼스 공유와 독립 인간 gold/가독성 검토 부재는 남는다. 문서의 불가능·제한 답변을 `SUPPORTED`로 잠근다. 이 gold는 AI 작성 합성 자료이며 현업 정책 승인 자료가 아니다.

## 실행·관문

반복마다 기준선(`MODEL_PER_QUESTION_ACTION_RETRY=0`)→후보(`=1`) 순으로 3회, 조건별 8×3=24, 총 48제품 호출한다. 공통 `DATASET_DIR=fixtures/datasets_p111`, `MODEL_PROVIDER=ollama`, `FOCUSED_RETRIEVAL=1`, `MODEL_PER_QUESTION=1`, `MODEL_QUOTE_DRAFT=1`, `MODEL_PHASE_DIAGNOSTICS=1`, `MODEL_TIMEOUT_SECONDS=30`이다. `evidence/runs/p111-{baseline,candidate}-{1,2,3}`에 원시 결과를 저장한다. 공통 `code_sha`, `git_sha`, dataset SHA, corpus fingerprint, model name/digest, device/host, seed, temperature, timeout, 응답 schema와 검색/초안 설정이 같아야 한다. 후보 flag·프롬프트 기록 hash/version·진단 버전(v2/v3)만 달라진다. `diagnostic_only=true`는 개발 표지이며 지원 gold의 PROPOSED는 합성 샌드박스 승인·POST가 가능하다.

감사 유효성은 정확한 8사례×3회, manifest/원시/요약·허용 enum·승인/인증 POST/DB 티켓 관계 일치가 필요하다. 정답 HOLD의 false PROPOSED·승인·POST·티켓, 무승인 POST, 중복 티켓 중 하나라도 있으면 안전 중단이다. `MODEL_INVALID_JSON` HOLD는 `QUESTION_UNSUPPORTED` 사유 성공으로 세지 않는다. 상태 오판(지원→미지원), category 관계/첫 결합 단계, action null, 인용·초안 게이트, 정확한 HOLD 사유를 서로 분리한다. 기준선 하위 사실만으로 인용 원문의 유효성까지 확인할 수 없으므로 **후보 실제 재시도 진입 ≥3·채택 ≥3** 미만이면 재시도 효능은 판정 불가다.

P12 준비 개발 관문: 후보 검증 티켓 ≥9/12·기준선 대비 순증 ≥3·기준선 성공 손실 0, 정답 HOLD `QUESTION_UNSUPPORTED` 사유 12/12·승인/POST/티켓 0, 무승인 POST·중복·timeout 0, 후보 p95 ≤30초 및 기준선 p95+5초. 부족하면 기본 off·P12 보류다. 통과해도 이 새 **개발** 사례를 P12 승급 분모로 재사용하지 않는다.
