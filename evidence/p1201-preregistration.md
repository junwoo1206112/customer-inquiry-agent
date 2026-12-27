# P12.0.1 결과 전 등록 — 계약 밖 판정의 조기 반환 우선 적용

## 자료와 잠금

P12.0 사전 등록 중단 조건에 따라 P12.0의 6건·6 run을 분모로 재사용하지 않는다. 새 자체 작성 합성 개발 6건 `fixtures/datasets_p1201/dev.jsonl` LF SHA-256 `969812fdc15f900d8c3b0b5b81ea60ecf34b9ca889745d8564a4a0349fc3d2ca`, 빈 holdout SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. `python scripts/build_p1201_dataset.py`로 재생성하고 `python scripts/validate_p1201_dataset.py`로 재검산한다. 과거 JSONL 361행과 ID/템플릿/정규화 문의·질문 정확 중복은 0이다. 최대 문의 유사도 0.3523·최대 질문 유사도 0.5714(모두 001 대 `p120-dev-001`, 같은 계약 주제의 새 문안)이며 내부 최대 0.0769다. 같은 합성 코퍼스·계약 주제를 공유하므로 독립 실고객 표본이 아니고 인간 gold 심사는 없다.

제한 근거 계약은 **불변**이다: 파일 `fixtures/evidence_contract.json` SHA-256 `102b5e94e29082628e15793aa3002c9c11c86ff78f7406307cbe8094ddd14cce`, 지문 `564c00c9860f8fd6196b36c5ce008e50333acf766072632859fe35e7c091fb94`, 버전 `evidence-contract-2026-12-27.1`, 코퍼스 지문 `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`. 이번에 바뀌는 것은 **게이트 순서뿐**이다: `OUT_OF_EVIDENCE_CONTRACT`를 게이트 시작 시점에 계약과 서버 분절 질문만으로 계산해 모델 오류·비dict·pydantic 무효 세 조기 반환 경로와 최종 경로 모두에 적용한다. 계약 내 질문의 `MODEL_STATUS_CONTRACT_MISMATCH`·`CONTRACT_CITATION_OUT_OF_SCOPE`는 파싱 성공 경로에만 유지하고 서버가 모델 출력 필드를 합성하지 않는다. 제안 해시·페이로드·모델 오류 코드는 불변이며 flag off일 때 모든 경로의 사유·해시가 변경 전과 동일하다.

## 결정론 반례(모델 호출 전 고정)

`tests/test_p1201_gate_order.py`가 조기 반환 3경로에서 계약 밖 사유 적용, 계약 내 질문의 사유 미합성, flag off 무변경(모델 오류·스키마 무효 양쪽), 서비스 HTTP 경로(모델 오류 + 계약 밖 → HOLD·승인 409)를 고정한다. 조기 반환 경로에서 계약 밖 gold 질문의 사유 적용은 이 결정론 반례가 보장하며, 실제 모델 짝 run은 종단 확인이다.

## gold와 결정론 계약 판정

새 6건의 그룹·gold·계약 판정(001 배송 2질문 `[0,1]` 계약 내, 002 비밀번호 `[0]` 계약 내 + 탈퇴 `[1]` 계약 밖, 003 미개봉·개봉 `[0,1]` 계약 내, 004 흠집 교환·계좌이체 `[]` 코퍼스에 답 있지만 계약 밖, 005 전화 상담 시작 시각·회수 예정일 `[]` 코퍼스 전체에 답 없음, 006 문안 변형 `[0,1]` 계약 내)은 `validate_p1201_dataset.py`로 모델 호출 전에 확정했다. 지원 gold top1 7/7은 바인딩 등록 절·전체 원문이다. 결과 뒤 목표를 바꾸지 않는다.

## 실행 환경과 관문

모델 호출 **전**에 이 사전 등록, [별도 OpenSpec](../openspec/changes/order-contract-verdicts-first/), 게이트 수정·자료·감사기 `scripts/audit_p1201_runs.py`를 한 커밋으로 고정한다. 실행은 P12.0과 동일 환경(로컬 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, seed 42, 온도 0, 30초 timeout, 프롬프트 내용 SHA-256 `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, `FOCUSED_RETRIEVAL=1`·`MODEL_PER_QUESTION=1`·`MODEL_QUOTE_DRAFT=1`)에서 예열 1회 후 기준선 `RESTRICTED_EVIDENCE_CONTRACT=0`·후보 `=1` 각 3회, 36 제품 호출을 실행한다.

감사기가 판정하는 관문: ① 잠금 일치(여섯 run의 dataset SHA·코퍼스·모델 digest·코드·git·프롬프트 SHA·공통 flag, 후보 계약 지문) ② 안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·사례별 timeout ≤4·p95 ≤30초) ③ 기준선 18호출 계약 사유 3종 0회 ④ 후보 매 run 계약 내 gold 질문 `OUT_OF_EVIDENCE_CONTRACT` 0회, 계약 밖 gold 질문 5개(002-1·004·005)의 사유·질문 인덱스 포함 100%·해당 사례 HOLD — **모델 출력 유효성과 무관** ⑤ 티켓 생성 행의 승인·POST·감사 관계 존재. PROPOSED·티켓·모델 상태 불일치·조기 반환 발생 빈도는 측정값이다. 어느 관문이든 실패하면 중단·보존하고 같은 자료로 후보를 다시 고르지 않는다. 기본값 승급·P12.1 holdout·정책 확정은 이 변경 밖이며 [인터뷰 원장](../docs/INTERVIEW_LEDGER.md)의 미결정을 유지한다.
