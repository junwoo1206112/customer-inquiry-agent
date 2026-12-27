# P11.5 작업

- [x] 새 합성 6건의 gold·top1 전체 인용 문장·LF SHA·과거/내부 중복, 목표/통제와 안전/원인 화면을 모델 호출 전에 고정한다. ([사전 등록](../../../evidence/p115-preregistration.md), 코드 `57ade747`)
- [x] 기본 off v5 `selected_full_hit`·`question_text_matches` 진단, manifest, 결정론적 단위/HTTP 반례, 원시 감사기를 구현한다. (`python -m pytest tests/test_p115_audit.py tests/test_p115_full_quote_diagnostics.py -q`, [코드 잠금](../../../evidence/p115-code-lock.json))
- [x] 실제 로컬 모델·loopback 6건×3회와 원시/구조/안전 감사를 수행하고 A/B/C AI 역할로 목표 2건의 독립 원인을 판정한다. ([정식 감사](../../../evidence/p115-audit.json), [판정](../../../evidence/p115-isolated-action-confirmation.md); 단독 원인·원인 확인 관문 실패)
- [x] 결과·실패·기본값·P12 조건·인수 문서와 원격 Python/Compose/OpenSpec strict CI를 기록한다. ([판정](../../../evidence/p115-isolated-action-confirmation.md), [Actions 52095045745](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52095045745): Python·Compose·OpenSpec strict 성공)
