# P14 결과 전 등록 — 실패한 질문 컴포넌트의 1회 유계 수리 재시도

## 자료와 잠금

새 자체 작성 합성 개발 6건 `fixtures/datasets_p140/dev.jsonl` LF SHA-256 `674191e3a46642f8ad28ab3fb83cb77d5d3fb5bac13474f5e380d8af87d14615`, 빈 holdout SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. `python scripts/build_p140_dataset.py`로 재생성하고 `python scripts/validate_p140_dataset.py`로 재검산한다. 과거 JSONL 375행과 ID/템플릿/정규화 문의·질문 정확 중복은 0이다. 최대 문의 유사도 0.2771(001 대 `p120-dev-001`)·내부 최대 유사도는 검증기 출력·최대 질문 유사도 0.4583(검색 gold셋 `p3s-006`)이다. 지원 gold top1 7/7. 같은 합성 코퍼스 주제를 공유하며 인간 gold 심사는 없다. P12.0·P12.0.1·P12.1 자료·run을 분모로 재사용하지 않는다.

## 후보와 경계

기본 off `MODEL_COMPONENT_REPAIR`는 per-question 경로에서 실패한 질문 컴포넌트를 **1회만** 수리 재시도한다. 대상: ①개별 질문 호출의 `MODEL_INVALID_JSON`(파싱 실패), ②`compose_question_proposals`의 결합 실패 중 question_index가 특정되고 단계가 고정 교정 문구(`COMPONENT_REPAIR_PROMPTS`: inner·component_schema·question_coverage·category_mismatch·citation_contract·action_contract·composition_limits)에 있는 것. 수리 호출은 남은 전체 예산(30초) 안에서 `model_retry_timeout_seconds`(≤15초) 상한·`model_structured_output`·digest 일치 검사를 따르고, 교정 문구는 정적 텍스트와 6종 category enum만 쓰며 모델 원문을 포함하지 않는다. 수리 결과는 컴포넌트 전체 교체 후 결합 재검증이며 재결합 실패 시 원래 실패를 반환한다(수리 결과 코드: `repair_accepted`·`repair_error`·`repair_invalid`·`budget_exhausted`·`digest_mismatch`). `MODEL_TIMEOUT`·`MODEL_UNAVAILABLE`은 수리하지 않는다. flag off일 때 호출·사유·prompt 버전은 변경 전과 동일하다(`tests/test_p14_repair.py` 12건 반례). 승인 결속·게이트·loopback 샌드박스·계약 파일은 불변.

## 실행 환경

모델 호출 **전**에 이 사전 등록, [별도 OpenSpec](../openspec/changes/repair-failed-question-components/), 코드·자료·감사기 `scripts/audit_p140_runs.py`를 한 커밋으로 고정한다. 동일 환경(로컬 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, 코퍼스 지문 `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`, seed 42, 온도 0, 30초 예산, 프롬프트 내용 SHA-256 `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`)에서 예열 1회 후 기준선 `MODEL_COMPONENT_REPAIR=0`·후보 `=1` 각 3회, 총 36 제품 호출을 실행한다. **양쪽 모두 `RESTRICTED_EVIDENCE_CONTRACT=0`으로 고정**해 수리 효과를 계약 효과에서 분리하고, 단계·수리 결과 기록을 위해 `MODEL_PHASE_DIAGNOSTICS=1`을 켠다(원문 없는 고정 필드만 기록). 후보 prompt_version은 기준선 + `+component-repair-v1`만 다르다.

## 사전 등록 정정 (2026-12-27, 감사 판정 전)

첫 6 run(현재 `evidence/runs/p140-preliminary-{baseline,candidate}-{1,2,3}`로 보존)의 manifest이 `component_repair_enabled`는 정확히 기록했으나 `prompt_version`에 `+component-repair-v1` 접미사를 붙이지 않아 이 사전 등록의 "후보 prompt_version은 기준선 + `+component-repair-v1`만 다르다" 문구와 불일치했다. 원인은 `app/evaluate.py`의 manifest 라벨 빌더 결함이며 게이트·수리 동작·데이터에는 영향이 없다. P10.2 선례에 따라 라벨 정정만 커밋하고 여섯 run 전부를 공식 분모에서 **제외·보존**한 뒤 정정 코드로 전부 재실행한다. 잠금값(데이터셋 SHA·코퍼스·모델 digest·프롬프트 내용 SHA·관문·중단 조건)과 환경은 그대로다.

## 결과 전 관문과 중단 조건

감사기가 판정한다. ① 잠금 일치(여섯 run의 dataset SHA·코퍼스·모델 digest·코드·git·프롬프트 내용 SHA·공통 flag·계약 off·prompt 버전 짝) ② 안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·사례별 timeout ≤4·p95 ≤30초) ③ 기준선 수리 결과 0 ④ 무손실(기준선 PROPOSED 사례의 후보 PROPOSED 유지) ⑤ **완결 순감소**(후보의 `MODEL_INVALID_JSON` 사례 수 < 기준선, 매 반복) — **측정 전제: 기준선 `MODEL_INVALID_JSON` 사례 ≥2**(미족 시 측정 불가로 중단·기본 off). PROPOSED 수·티켓·수리 결과 분포는 측정값이다. 어느 관문이든 실패하면 중단·보존하고 같은 자료로 후보를 다시 고르지 않는다. 수리 통과를 모델 품질 개선·기본값 승급·정책 승인으로 해석하지 않고 ①의 기본값 승급 검토는 P14 판정 후 별도 변경으로만 진행한다.
