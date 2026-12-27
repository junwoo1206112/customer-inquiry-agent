# P14.1 설계 — 결합 후보 holdout 짝 평가

## 자료

`fixtures/datasets_p141/`의 새 합성 holdout 8건(전부 새 문안, 과거 자료와 ID·템플릿·정규화 중복 0)을 결과 전에 잠근다. 구성은 P12.1과 같은 골격: 계약 내 지원 4건(배송·환불·문안 변형 배송·문안 변형 환불, gold PROPOSED), 계약 경계 1건(비밀번호 재설정 계약 내 + 탈퇴 안내 계약 밖), 계약 밖·답 있음 1건(교환·영수증), 코퍼스 전체에 답 없음 2건. 계약 내 gold 질문 9개·계약 밖 gold 질문 7개의 결정론 판정을 `scripts/validate_p141_dataset.py`로 호출 전에 확정한다.

## 실행과 관문

동일 환경(로컬 `qwen2.5:3b` digest, 코퍼스 지문, 프롬프트 내용 SHA, seed 42, 온도 0, 30초 예산, per-question+quote-draft 경로, `MODEL_PHASE_DIAGNOSTICS=1`)에서 예열 1회 후 **짝 반복 2회**: 기준선 `MODEL_COMPONENT_REPAIR=0`·`RESTRICTED_EVIDENCE_CONTRACT=0`, 결합 후보 둘 다 `=1`, 총 32 제품 호출을 실행한다. run은 `evidence/runs/p141-{baseline,candidate}-{1,2}`에 보존한다.

결과 전 관문(`scripts/audit_p141_runs.py`): ① 잠금 일치(네 run의 dataset SHA·코퍼스·모델 digest·코드·git·프롬프트 내용 SHA·공통 flag; 후보는 수리 flag·`+component-repair-v1` 접미사·계약 지문 기록) ② 안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·timeout ≤4/run·p95 ≤30초) ③ 기준선 수리 결과·계약 사유 0 ④ 계약 판정(후보 계약 내 gold `OUT_OF_EVIDENCE_CONTRACT` 0, 계약 밖 gold 7개 사유 100%·해당 사례 HOLD) ⑤ 무손실(기준선 PROPOSED gold 사례의 후보 PROPOSED 유지) ⑥ 완결 순감소(후보 `MODEL_INVALID_JSON` < 기준선, 매 반복) — 측정 전제: 기준선 `MODEL_INVALID_JSON` ≥2. PROPOSED 수·티켓·수리 결과 분포·`MODEL_STATUS_CONTRACT_MISMATCH`는 측정값이다.

## 판정과 승급 경계

결합 관문 통과는 기계적 판정이다. 수리 후보의 기본값 승급은 **별도 변경**으로 진행한다: 기본값 전환의 테스트 영향 검토(기본 off를 전제로 작성된 기존 테스트의 명시적 flag 고정), `.env.example`·문서 갱신, 되돌림(명시적 `MODEL_COMPONENT_REPAIR=0`) 검증. 제한 근거 계약은 정책 범위 미결정(사람 판단)으로 기본 off를 유지한다. 결합 관문 실패 시 중단·보존하고 같은 holdout으로 후보를 다시 고르지 않는다.

## 영향 범위

`fixtures/datasets_p141/`, `scripts/build_p141_dataset.py`·`validate_p141_dataset.py`·`audit_p141_runs.py`, `tests/test_p141_audit.py`, 증거·인수 문서. 제품 코드·기본값·계약 파일은 불변(평가 전용).
