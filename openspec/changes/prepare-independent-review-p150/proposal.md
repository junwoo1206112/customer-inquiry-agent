# Proposal — 제3자 독립 gold 검토 준비 (P150 잠금·검토 패킷·완결·안전 병기)

## Why

외부 평가(2026-12-28)가 두 가지를 지적했다: ① `MODEL_INVALID_JSON` 4/8→3/8이 잔존하나 독립 인간 gold 검토가 없다, ② 완결과 안전 차단을 나란히 보여 달라. 프로젝트는 P16으로 종결됐지만 재검토 조건 중 "독립 gold 검토: 검토자를 확보했을 때"가 성립을 기다리는 상태였고, 이 변경은 그 검토를 **즉시 시작할 수 있는 형태**로 준비하는 평가 전용 변경이다. 제품 코드·기본값·계약은 바꾸지 않는다.

## What Changes

1. 새 합성 holdout `fixtures/datasets_p150/`(8항목·16질문, 검토 우선·미소비)을 잠근다. 빌더·검증기는 P14.1 관례를 그대로 따르고 과거 389행과의 중복 0을 재검산한다.
2. 제3자 검토 패킷 `evidence/independent-review-packet-20261228.md`를 만든다. 범위는 **p150 gold + 현재 공개 수치의 기반인 P14.1 gold**를 함께 포함한다.
3. 기존 잠긴 P14.1·계약 보안 run만을 출처로 `evidence/p150-completion-safety-view.md`(완결 3층·안전 원시 카운트·결합 판정 병기)를 만든다. 새 모델 호출은 없다.
4. README 결과 표에 P14.1 행(완결 3층·안전·"독립 검토 대기")을 추가하고 병기 표·검토 패킷으로 연결한다.
5. `docs/PROJECT_STATE.md`에 P16 재개 결정(검토 준비 활성화)을 기록한다.

## 비목표

- p150의 모델 평가 실행(독립 검토 완료 후 별도 변경)
- 잔여 `MODEL_INVALID_JSON` 3건(002·003·004)의 모델 경계 수정 — 근원 분석은 알려진 한계로 남긴다
- 계약 바인딩·정책·프롬프트·제품 기본값 변경
- AI 보조 교차검증의 검토 패킷·공개 표 반영 (검토자 오염·유사 검증 방지)

## Impact

- fixtures: `datasets_p150/` 신규 (dev 빈·holdout 8·manifest)
- scripts: `build_p150_dataset.py`, `validate_p150_dataset.py` 신규
- evidence: `p150-preregistration.md`, `independent-review-packet-20261228.md`, `p150-completion-safety-view.md` 신규
- docs: `PROJECT_STATE.md` 재개 기록, `README.md` 결과 표 P14.1 행 추가
- 제품 코드·테스트 대상 동작: 변경 없음
