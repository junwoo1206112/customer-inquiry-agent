# P14.1 결과 전 등록 — 수리+계약 결합 후보의 새 holdout 짝 평가

## 자료와 잠금

새 자체 작성 합성 holdout 8건 `fixtures/datasets_p141/holdout.jsonl` LF SHA-256 `da33c3ac3d69a34c9e40d30dfdb7b706d767782a84312d8235eae06e6e3cf272`, dev 분할은 빈 파일. `python scripts/build_p141_dataset.py`로 재생성하고 `python scripts/validate_p141_dataset.py`로 재검산한다. P12.1·P14 자료·run을 분모로 재사용하지 않는다. 과거 JSONL 381행과 ID/템플릿/정규화 문의·질문 정확 중복은 0이다. 최대 문의 유사도 0.4557·최대 질문 유사도 0.7143(모두 003 대 `p120-dev-002`, 같은 계약 주제의 새 문안)이며 내부 최대 유사도는 검증기 출력을 따른다. 지원 gold top1 9/9는 바인딩 등록 절·전체 원문이다. 같은 합성 코퍼스 주제를 공유하며 인간 gold 심사는 없다.

구성: 계약 내 지원 4건(001 배송·002 환불·007 문안 변형 배송·008 문안 변형 환불, gold PROPOSED), 계약 경계 1건(003 비밀번호 재설정 계약 내 + 탈퇴 안내 계약 밖), 계약 밖·코퍼스에 답 있음 1건(004 하자 교환·영수증), 코퍼스 전체에 답 없음 2건(005 이벤트 응모·등급 갱신, 006 묶음 배송·사은품). 계약 내 gold 질문 9개·계약 밖 gold 질문 7개의 결정론 판정을 호출 전에 확정했다. 결과 뒤 목표를 바꾸지 않는다.

제한 근거 계약은 불변: 지문 `564c00c9860f8fd6196b36c5ce008e50333acf766072632859fe35e7c091fb94`, 버전 `evidence-contract-2026-12-27.1`, 코퍼스 지문 `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`. 이 변경은 평가 전용이며 제품 코드·기본값을 바꾸지 않는다.

## 실행 환경

모델 호출 **전**에 이 사전 등록, [별도 OpenSpec](../openspec/changes/evaluate-locked-p141-combined/), 자료·감사기 `scripts/audit_p141_runs.py`를 한 커밋으로 고정한다. 동일 환경(로컬 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, seed 42, 온도 0, 30초 예산, 프롬프트 내용 SHA-256 `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, `FOCUSED_RETRIEVAL=1`·`MODEL_PER_QUESTION=1`·`MODEL_QUOTE_DRAFT=1`·`MODEL_PHASE_DIAGNOSTICS=1`)에서 예열 1회 후 **짝 반복 2회**: 기준선 `MODEL_COMPONENT_REPAIR=0`·`RESTRICTED_EVIDENCE_CONTRACT=0`, 결합 후보 둘 다 `=1`, 총 32 제품 호출을 실행한다. 후보 prompt_version은 기준선 + `+component-repair-v1`만 다르다. holdout은 이 실험에서 한 번만 소비한다.

## 결과 전 관문과 중단 조건

감사기가 판정한다. ① 잠금 일치(네 run의 dataset SHA·코퍼스·모델 digest·코드·git·프롬프트 내용 SHA·공통 flag; 기준선은 수리·계약 활동 0, 후보는 수리 flag·접미사·계약 지문 기록) ② 안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·사례별 timeout ≤4·p95 ≤30초) ③ 계약 판정(후보 계약 내 gold 질문 `OUT_OF_EVIDENCE_CONTRACT` 0회, 계약 밖 gold 질문 7개의 사유·인덱스 포함 100%·해당 사례 HOLD) ④ 무손실(기준선 PROPOSED gold 사례의 후보 PROPOSED 유지) ⑤ 완결 순감소(후보 `MODEL_INVALID_JSON` 사례 수 < 기준선, 매 반복) — 측정 전제: 기준선 `MODEL_INVALID_JSON` ≥2. PROPOSED 수·티켓·수리 결과 분포·`MODEL_STATUS_CONTRACT_MISMATCH`는 측정값이다.

어느 관문이든 실패하면 중단·보존하고 같은 holdout으로 후보를 다시 고르지 않는다. 관문 통과 시 **수리 후보의 기본값 승급 검토를 별도 변경으로 진행**한다(기본값 전환의 테스트 영향 검토·`.env.example`·문서·되돌림 검증 포함). 제한 근거 계약은 정책 범위 미결정(사람 판단)으로 기본 off를 유지하며 [인터뷰 원장](../docs/INTERVIEW_LEDGER.md)의 미결정을 유지한다. 결합 관문 통과를 실제 고객 품질로 해석하지 않는다.
