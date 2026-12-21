# P8.1 작업

- [x] 관측 필드·경계·오류 종류·민감 정보 제외와 P8.2와의 구분을 OpenSpec·HANDOFF·인터뷰 원장에 선행 고정한다. ([P8.1 증거](../../../evidence/p81-nonstream-phase-diagnostics.md))
- [x] 기본 off 설정, 제품 `stream:false` 단계 계측, 시도별 이벤트/평가 원시 행·manifest 출처를 구현한다. 기존 요청·HOLD·승인·도구 경계를 유지한다. (코드 `1f32ff2`, [원시 manifest](../../../evidence/runs/p81-dev-phase-observation/manifest.json))
- [x] 합성 단계 오류/정상·민감 정보 차단·HTTP 계약 회귀와 실제 로컬 모델 단회에서 결과·분모·SHA를 검증한다. (`python -m pytest -q tests/test_p81_model_phases.py`, [기계 감사](../../../evidence/p81-phase-audit.json))
- [x] A/B/C 교차 검토, 증거·README/인수 상태, 원격 Python/Compose/OpenSpec strict CI와 깨끗한 Git 상태를 기록한다. ([P8.1 증거](../../../evidence/p81-nonstream-phase-diagnostics.md), [Actions 50729505492](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50729505492) 성공)
