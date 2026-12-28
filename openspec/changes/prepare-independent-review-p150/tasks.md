# P150 작업

- [x] 새 검토 우선 합성 holdout 8건·빌더·검증기를 결과 전(모델 호출 전)에 잠그고 사전 등록을 기록한다. 작성 순서 고지(과거 실패 양상을 알고 작성·과거 세대와 직접 비교 불가)와 계승 경로(gold 오류 시 `datasets_p151`로 교체, 그 자리 수정 금지)를 사전 등록에 명시한다. ([사전 등록](../../../evidence/p150-preregistration.md), `python scripts/validate_p150_dataset.py` 판정 확정: 지원 gold top1 9/9·계약 판정 일치·과거 389행 중복 0)
- [x] 제3자 검토 패킷을 작성한다. 범위는 p150 gold와 현재 공개 수치의 기반인 P14.1 gold를 함께 포함하고, 재검증 명령·판정 기록 규칙·소비 게이트를 명시한다. AI 보조 교차검증은 패킷에서 배제한다. ([패킷](../../../evidence/independent-review-packet-20261228.md))
- [x] 기존 잠긴 P14.1 run만으로 완결(3층)·안전(원시 카운트)·결합 판정을 병기한 표를 만들고, 모든 셀에 감사·run 출처와 "독립 인간 검토 대기"를 붙인다. 4/8→3/8이 항목 1건 차이임을 명시한다. ([병기 표](../../../evidence/p150-completion-safety-view.md))
- [x] README 결과 표에 P14.1 행을 추가하고 병기 표·검토 패킷으로 연결한다.
- [x] `docs/PROJECT_STATE.md`에 P16 재개 결정(독립 검토 준비 활성화)을 기록한다.
- [x] A/B/C 후속 검토의 QA 지적을 반영한다. 검토 준비 패킷을 완료 기록 후보에서 제외하고, 범용 로컬 모델·안정성 평가 함수의 p150 실행을 차단하며, 반복 티켓 분모를 회당 3/3·총 6/6으로 명시한다. (`tests/test_evaluation.py::test_p150_cannot_enter_generic_model_runner`, `python scripts/validate_p150_dataset.py`)
- [ ] 검토자 확보 후 프로토콜 4단계를 수행하고 `evidence/independent-review-<날짜>.md`에 기록한다. (검토자 미확보 — 대기)
- [ ] 검토 완료 후 p150 모델 평가의 관문 기준치를 실행 전에 별도 등록하고 짝 반복 2회 평가를 실행한다. (선행: 위 항목)
- [x] 잔여 `MODEL_INVALID_JSON` 3건(002·003·004)의 보존 run **진단 단계**를 분류해 알려진 한계에 보강한다. 모델 원문이 없어 근본 원인 확정은 보류한다. ([읽기 전용 분류](../../../evidence/p141-residual-failure-classification.md))
