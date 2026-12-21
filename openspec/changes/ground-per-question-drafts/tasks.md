# P8.15 작업

- [x] 기존 질문별 구성에서 한 프롬프트 변경·동시 품질/안전 관문을 결과 전 등록한다.
- [x] 버전·해시/개발 짝 감사와 안전 반례를 구현한다. (`scripts/compare_p815_grounding.py`, P8.14 질문별 세그먼트 게이트 반례 유지)
- [x] dev-021/023 각 조건 3회 실제 제품 run을 수집·판정한다. ([원시·감사](../../../evidence/p815-grounded-per-question-development.md): dev-021 3/3, dev-023 0/3, 후보 p95 4,009.75ms, 안전 이벤트 0/12)
- [x] A/B/C·인수·전체 테스트·원격 strict CI를 기록한다. ([개발 증거](../../../evidence/p815-grounded-per-question-development.md), [원격 CI 성공](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50883391673), [인수 상태](../../../docs/NEXT_PHASES.md))
