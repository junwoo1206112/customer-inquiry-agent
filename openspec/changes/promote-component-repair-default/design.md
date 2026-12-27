# P14.2 설계 — 수리 기본값 승급

## 전환과 근거

`app/config.py`의 `model_component_repair` 기본값을 `False`에서 `True`로 바꾼다. 근거: ① P14 개발 관문(완결 순감소 5/6→3/6·무손실·안전) ② P14.1 결합 holdout 관문(4/8→3/8·계약 판정·무손실·안전·p95 ≤8854.91ms) 통과 ③ 수리는 저장 전 전체 게이트 재검증을 강제하는 순수 메커니즘으로 오답 위험이 없고 실패 사례에만 최대 1회·15초 상한 추가 호출이 발생한다. 계약(`RESTRICTED_EVIDENCE_CONTRACT`)은 정책 미결정으로 기본 off 유지.

## 테스트 영향과 되돌림

기본 off를 암묵 사용하던 6개 테스트 설정(`test_p10_composition_diagnostics` 2곳·`test_p112_p113_candidates`·`test_p114_citation_diagnostics`·`test_p115_full_quote_diagnostics`·`test_p11_action_retry`)에 `model_component_repair=False`를 명시해 기존 기대를 고정한다. `test_p14_repair.py`의 flag-off 회귀(`test_p1402`)가 이미 명시적 False로 되돌림 경로를 검증한다. `.env.example`에 기본값 1과 명시적 `=0` 되돌림을 문서화한다.

## 영향 범위

`app/config.py`(기본값 1줄), `.env.example`, 6개 테스트 설정의 명시적 flag, README·PROJECT_STATE·NEXT_PHASES·HANDOFF·원장의 상태 표현. 수리 동작 코드·게이트·계약·승인은 불변.
