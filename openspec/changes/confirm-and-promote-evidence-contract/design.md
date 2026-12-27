# P15 설계 — 정책 확정·상태 승격·기본값 승급

## 정책 확정과 상태 승격

소유자 확정 3건(5바인딩 유지·"검토 필요한 범위 밖" 표현 유지·quote 초안 인정)을 [인터뷰 원장](../../docs/INTERVIEW_LEDGER.md)에 기록한다. `fixtures/evidence_contract.json`의 `policy_status`를 `owner-approved-2026-12-27`로 바꾸고 `approval_ref`로 원장 기록을 가리킨다. 로더는 `draft-pending-human-approval`과 `owner-approved-2026-12-27`만 허용하고 다른 값은 고정 오류로 거절한다(기존 "human-approved" 거절 반례 유지). 바인딩 내용은 불변이므로 결정론 계약 판정도 불변이다.

계약 파일 내용 변경으로 지문(파일 canonical 해시)이 바뀐다. 과거 감사기의 지문 lock은 **run manifest 검증용**으로 그대로 유효하며(과거 run은 승격 전 지문을 기록), 데이터셋 검증기 테스트의 지문 동일 단정은 결정론 판정 맵·dataset SHA 등의 불변량 검증으로 교체한다.

## 기본값 승급

`app/config.py`의 `restricted_evidence_contract` 기본값을 `True`로 승급한다. 근거는 P12.1(계약 밖 사유 100%·성공 무손실)·P14.1(결합 관문 통과) 두 holdout 관문이며, P14.2와 동일하게 새 평가 없이 기존 관문을 인용한다. 수리 기본값(on, P14.2)과 함께 데모 기본 경로는 "검토된 5유형만 인용 기반 답변+티켓, 나머지는 결정론 HOLD+사람 승인"이 된다.

테스트 경계: `tests/conftest.py`의 `make_settings` 기본값에 `restricted_evidence_contract=False`를 고정해 기존 계약·fixture·평가 테스트의 기대를 보존하고, 계약 전용 테스트(`test_p120_*` 등)는 이미 명시적 값을 쓴다. 커밋된 기본값(계약 on·수리 on)과 승인 상태는 문서 정합성 테스트가 검증한다. 되돌림은 명시적 `RESTRICTED_EVIDENCE_CONTRACT=0`이며 `.env.example`·README에 기록한다.

## 표현 정렬

README·PROJECT_STATE·NEXT_PHASES·HANDOFF·원장을 최종 상태(계약·수리 기본 on, 남은 사람 결정: D1 공개 배포·독립 gold 검토·모델 능력 경계)에 맞춘다. 공개 카드의 "기본 off" 문구를 최종 상태로 갱신하고 게시·화면 검증을 `evidence/p15-portfolio-publication.md`에 기록한다(P13 방식).

## 영향 범위

`fixtures/evidence_contract.json`(상태·approval_ref), `app/evidence_contract.py`(허용 상태), `app/config.py`(기본값), `tests/conftest.py`(테스트 경계), `tests/test_p120_contract_gate.py`·`test_p120_audit.py`·`test_p121_audit.py`·`test_p141_audit.py`·`test_p13_docs.py`(상태·불변량 단정), `.env.example`, README·인수·페이즈 문서, 공개 카드. 게이트·승인·도구·바인딩 내용은 불변.
