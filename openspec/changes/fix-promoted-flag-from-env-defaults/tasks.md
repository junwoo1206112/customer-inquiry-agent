# P17 작업

- [x] `from_env()`의 두 승급 flag에 명시적 기본값 True를 전달하고 동작 기반 테스트(미설정 on·`=0` off)로 고정한다. (`python -m pytest tests/test_p13_docs.py -q` 7건 통과)
- [x] 실제 구성 경로(`create_app(from_env())`)와 로컬 실행기 부팅 실측으로 계약 밖 HOLD 사유를 검증한다. (실행기 실측 `STATE: HOLD`, `REASONS: QUESTION_UNSUPPORTED,OUT_OF_EVIDENCE_CONTRACT`, [인수](../../../docs/HANDOFF.md))
- [x] 페이즈 문서의 낡은 다음 단계 안내와 후속 작업 목록의 완료·보류 항목을 정리하고 정합성 검사를 보강한다. (`python -m pytest -q`, [needle 보강](../../../tests/test_p13_docs.py))
