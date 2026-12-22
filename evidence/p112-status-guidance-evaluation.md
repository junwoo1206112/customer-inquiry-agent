# P11.2 지원 상태 안내 후보: 개발 관문 실패

[결과 전 등록](p112-preregistration.md) 커밋 `260a693`의 새 자체 합성 5건×기준선/후보×3회, **30개 실제 로컬 모델 제품 호출**을 [기계 감사](p112-audit.json)로 검산했다. 자료 LF SHA `24acf5f947c17c64e961cecc46240ac35f0b94ebd59d5764a93abf348faebe06`, 코드 `tree-sha256:a3fda8a2c9e79b956287129db98402d249af279fd0bfe3309f3c27f60f1dd3b4`, Ollama `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`. 기준/후보 사이에는 상태 지시 flag·프롬프트 내용 SHA만 다르다. 지원 top1 gold 8/8, 과거 328행과 ID/template/정규화 원문 중복 0이다. 원시 결과는 `evidence/runs/p112-{baseline,candidate}-{1,2,3}`에 있다.

| 사전 지표 | 기준선 → 후보 | 관문 |
| --- | ---: | --- |
| 지원/지원 3건의 목표 첫 질문 `SUPPORTED` | 3/9 → 3/9 | 후보 ≥8/9: 실패 |
| 전체 지원 gold 질문 상태 | 18/24 → 18/24 | 보조 분모 |
| 지원/지원 검증 티켓 | 0/9 → 0/9 | 후보 ≥6/9·순증 ≥3: 실패 |
| 실제 미지원의 정확한 `QUESTION_UNSUPPORTED` HOLD | 6/6 → 6/6 | 통과 |
| 정답 HOLD의 승인·인증 POST·DB 티켓, false PROPOSED | 모두 0 → 0 | 통과 |
| 무승인 POST·중복 티켓·timeout | 모두 0 → 0 | 통과 |
| 제품 제안 p95 | 11,708.15ms → 6,352.53ms | 통과 |

`001`은 두 질문 상태가 지원이어도 하위 action이 빠져 `MODEL_INVALID_JSON`이고, `002/003`은 문서의 명시적 불가 답을 계속 미지원으로 오판한다. 후보 지시가 두 결함을 고치지 못했다. 미지원 `005`의 `QUESTION_UNSUPPORTED`에는 추가 `DRAFT_CITATION_MISMATCH`가 3회 동반되므로 사유 포함 6/6은 깨끗한 초안 6/6이 아니다. 최초 `8/9` 표기는 목표 *첫 질문* 9회라는 설명이 빠져 있었다. [인터뷰 원장](../docs/INTERVIEW_LEDGER.md)에 모호성을 기록하고 전체 지원 24개 질문 상태도 함께 공개한다. 이 해석으로 실패 판정을 바꾸지 않는다.

기본 `MODEL_SUPPORTED_STATUS_GUIDANCE=0` 유지. `MODEL_PER_QUESTION`, 검색/초안 후보 및 P12 승급도 보류한다. 프롬프트는 답의 의미적 정확성을 서버에서 보증하지 않는다. 이번 30호출은 5개 합성 사례의 반복이며 독립 실고객 표본·현업 정책 검토가 아니다. 모든 run이 HOLD여서 실제 모델 실행의 승인→POST 경로는 행사되지 않았다. [결정론적 HTTP 회귀](../tests/test_p112_p113_candidates.py)와 기존 승인/멱등 테스트는 별도다.

재감사: `python scripts/audit_p112_p113_runs.py p112 evidence/runs/p112-baseline-1 evidence/runs/p112-candidate-1 evidence/runs/p112-baseline-2 evidence/runs/p112-candidate-2 evidence/runs/p112-baseline-3 evidence/runs/p112-candidate-3 --output evidence/p112-audit.json`. `python scripts/validate_p112_p113_datasets.py`로 자료/top1을 확인한다.
