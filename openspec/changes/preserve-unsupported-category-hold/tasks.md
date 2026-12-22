# P11.3 작업

- [x] 새 합성 개발 6건·LF SHA·교차/동일 category top1·과거 중복과 관문을 [재등록 커밋 25f918f](../../../evidence/p113-preregistration-amendment.md)에 고정했다. `python scripts/validate_p112_p113_datasets.py`.
- [x] 기본 off 결합 후보·manifest와 HOLD/승인/POST 및 기존 멱등/loopback HTTP 회귀를 구현·검증했다. `python -m pytest -q`.
- [x] 실제 모델 기준선/후보 각 3회, [원시 감사](../../../evidence/p113-category-hold-evaluation.md)와 A/B/C 판정으로 사유 관문 실패·기본 off를 확인했다. `python scripts/audit_p112_p113_runs.py p113 ... --output evidence/p113-audit.json`. 최초 36호출은 진단 분모로 제외했다.
- [x] 기본 off·한계·인수 문서와 원격 Python/Compose/OpenSpec strict CI를 기록했다. [결과](../../../evidence/p113-category-hold-evaluation.md), [Actions 51159668495](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51159668495) 전 단계 통과.
