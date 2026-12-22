# P11.2 작업

- [x] 새 합성 개발 5건·LF SHA·top1/미지원/중복과 수치/안전 중단 조건을 [커밋 260a693의 사전 등록](../../../evidence/p112-preregistration.md)에 고정했다. `python scripts/validate_p112_p113_datasets.py`.
- [x] 기본 off 상태 지시·manifest·서버 게이트 불변성과 HTTP 반례를 구현·검증했다. `python -m pytest tests/test_p112_p113_candidates.py -q`.
- [x] 실제 모델 기준선/후보 각 3회, [원시 감사](../../../evidence/p112-status-guidance-evaluation.md)와 A/B/C 판정으로 개발 관문 실패·기본 off를 확인했다. `python scripts/audit_p112_p113_runs.py p112 ... --output evidence/p112-audit.json`.
- [x] 기본 off·한계·인수 문서와 원격 Python/Compose/OpenSpec strict CI를 기록했다. [결과](../../../evidence/p112-status-guidance-evaluation.md), [Actions 51159668495](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51159668495) 전 단계 통과.
