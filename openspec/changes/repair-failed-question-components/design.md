# P14 설계 — 컴포넌트 수리 재시도

## 메커니즘

`PerQuestionOllamaProvider.propose`의 실패 지점은 두 가지다: ①개별 질문 호출의 JSON 파싱 실패(`MODEL_INVALID_JSON`, `missing_content`/`model_json_invalid` 포함), ②모든 컴포넌트 생성 후 `compose_question_proposals`의 결합 검증 실패(`CompositionError`, stage·question_index 포함). `MODEL_COMPONENT_REPAIR=1`일 때 각 지점에서 **1회만** 수리를 시도한다.

수리 호출은 기존 action 재시도와 같은 경계를 따른다: 남은 전체 예산(`model_timeout_seconds` 30초) 안에서 `model_retry_timeout_seconds`(≤15초) 상한, `model_structured_output=True`, digest 일치 검사. 추가 입력은 **단계별 고정 교정 문구**(`COMPONENT_REPAIR_PROMPTS`)뿐이다: `inner`·`component_schema`·`question_coverage`·`category_mismatch`(예상 category는 6종 enum 값만)·`citation_contract`·`action_contract`·`composition_limits`. 모델 원문·동적 텍스트는 포함하지 않는다. 온도 0·seed 고정에서도 교정 문구가 입력을 바꿔 새 출력을 유도한다.

수리 결과는 컴포넌트 전체 교체 후 결합을 **처음부터 재검사**한다. 재결합 실패·수리 호출 실패·예산 초과·digest 불일치는 원래 실패를 그대로 반환하고 수리 결과 코드(`repair_accepted`·`repair_error`·`repair_invalid`·`budget_exhausted`·`digest_mismatch`)를 `CompositionDiagnostic`에 기록한다(허용 목록 확장). flag off일 때 호출·사유·prompt 버전은 변경 전과 동일하다. `MODEL_TIMEOUT`·`MODEL_UNAVAILABLE`은 수리하지 않는다(이중 지연 방지). prompt_version은 flag on 시 `+component-repair-v1` 접미사를 붙인다.

## 평가

새 합성 개발 6건(`fixtures/datasets_p140/`, 전부 새 문안, 과거 중복 0)을 결과 전에 잠근다. 기준선 `MODEL_COMPONENT_REPAIR=0`·후보 `=1` 각 3회, 공통으로 `RESTRICTED_EVIDENCE_CONTRACT=0`(계약 효과 분리)·per-question+quote-draft 고속 경로·seed 42·온도 0·30초 예산, 예열 1회 별도. 진단 기록을 위해 `MODEL_PHASE_DIAGNOSTICS=1`을 켠다(원문 없는 단계·수리 결과만 기록).

관문(`scripts/audit_p140_runs.py`): ① 잠금 일치 ② 안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·사례별 timeout ≤4·p95 ≤30초) ③ 무손실(기준선 PROPOSED 사례의 후보 PROPOSED 유지) ④ 완결 순감소(후보의 `MODEL_INVALID_JSON` 사례 수 < 기준선, 매 반복) — 측정 전제: 기준선 `MODEL_INVALID_JSON` ≥2. PROPOSED 수·티켓·수리 단계 분포는 측정값이다. 전제 미족·관문 실패 시 중단·보존·기본 off.

## 영향 범위

`app/config.py`(flag 1종), `app/providers.py`(교정 문구·`_repair_hint` 인자·진단 결과 허용 목록 확장), `app/per_question.py`(수리 분기), `app/evaluate.py`(manifest 기록), `fixtures/datasets_p140/`, `scripts/build_p140_dataset.py`·`validate_p140_dataset.py`·`audit_p140_runs.py`, `tests/test_p14_repair.py`·`tests/test_p140_audit.py`, 증거·인수 문서. 게이트·승인·도구·계약 파일·기본값은 불변.
