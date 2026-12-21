# P8.2 작업

- [x] 선행 OpenSpec과 HANDOFF에 실험 조건·판정 한계를 고정한다. (커밋 `03cb962`, [증거](../../../evidence/p82-repeated-product-diagnosis.md))
- [x] 새 합성 개발 2건을 질문별 gold와 함께 자료 manifest/LF SHA로 잠그고 검증한다. ([자료 감사](../../../evidence/p82-dataset-audit.json), `python scripts/validate_p82_dataset.py --output evidence/p82-dataset-audit.json`)
- [x] 고정 코드·모델·설정에서 5건×3회 순차 제품 run과 원시·안전 감사를 남긴다. ([반복 감사](../../../evidence/p82-repeat-audit.json), `python scripts/analyze_p82_repeats.py evidence/runs/p82-dev-repeat-1 evidence/runs/p82-dev-repeat-2 evidence/runs/p82-dev-repeat-3 --output evidence/p82-repeat-audit.json`)
- [x] A/B/C 검토, 원인 판정 또는 P9 보류, 인수 문서·CI를 기록한다. ([P9 보류](../../../evidence/p9-candidate-decision.md), [Actions 50733274409](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50733274409) 성공)
