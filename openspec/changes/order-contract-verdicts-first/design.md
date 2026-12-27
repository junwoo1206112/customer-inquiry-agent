# P12.0.1 설계 — 조기 반환 앞의 계약 밖 판정

## 결함과 수정

P12.0 감사에서 004의 계약 밖 질문 2개가 `MODEL_INVALID_JSON` 조기 반환 경로에서 `OUT_OF_EVIDENCE_CONTRACT`를 받지 못했다. `app/gate.py`의 `evaluate_proposal`은 모델 오류·비dict 응답·pydantic 검증 실패 세 경로에서 본문 검사 전에 반환하므로, 본문 뒤에 배치된 계약 판정에 도달하지 못한다.

수정은 순서뿐이다. 계약 밖 판정(`_out_of_contract_reasons`)을 게이트 시작 시점에 계약과 서버 분절 질문만으로 계산해 세 조기 반환 경로와 최종 경로 모두에 사유로 추가한다. 계약 내 질문의 모델 상태 비교(`MODEL_STATUS_CONTRACT_MISMATCH`)·인용 범위 검사(`CONTRACT_CITATION_OUT_OF_SCOPE`)는 모델 출력이 필요하므로 파싱 성공 경로에만 유지한다. 서버는 어떤 필드도 보충하지 않고 제안 해시·페이로드·모델 오류 코드는 바뀌지 않는다. flag off일 때 추가 사유가 0개이므로 모든 경로의 결과가 변경 전과 바이트 수준으로 동일하다.

## 재평가 자료와 관문

사전 등록 중단 조건에 따라 P12.0의 6건·6 run을 분모로 재사용하지 않는다. `fixtures/datasets_p1201/`의 새 합성 6건(같은 그룹 구조, 전부 새 문안: 계약 내 배송 2질문, 비밀번호/탈퇴 경계, 미개봉·개봉 환불, 계약 밖이지만 코퍼스에 답 있음, 코퍼스 전체에 답 없음, 문안 변형)을 결과 전에 잠근다. 계약 파일은 불변(지문 `564c00c9…`)이며 게이트 순서만 바뀐다.

실행 환경은 P12.0과 동일(예열 1회, 기준선 `RESTRICTED_EVIDENCE_CONTRACT=0`·후보 `=1` 각 3회, 36 제품 호출, seed 42·온도 0·30초 timeout, per-question+quote-draft 고속 경로)이다. 관문은 잠금 일치·안전·기준선 계약 사유 0·계약 내 gold `OUT_OF_EVIDENCE_CONTRACT` 0·계약 밖 gold 사유 100%(모델 출력 유효성과 무관)이며 감사기 `scripts/audit_p1201_runs.py`가 판정한다. 조기 반환 경로의 계약 밖 판정은 결정론 반례(`tests/test_p1201_gate_order.py`)로 먼저 고정한다. PROPOSED·티켓·모델 상태 불일치는 측정값이다.

## 영향 범위

`app/gate.py`(사유 분리·조기 반환 적용), `fixtures/datasets_p1201/`, `scripts/build_p1201_dataset.py`·`validate_p1201_dataset.py`·`audit_p1201_runs.py`, `tests/test_p1201_gate_order.py`·`tests/test_p1201_audit.py`, 증거·인수 문서. 계약 파일·바인딩·프롬프트·검색·승인·도구·기본값은 불변이다. P12.1 holdout·정책 확정은 이 변경 밖이다.
