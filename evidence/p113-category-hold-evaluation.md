# P11.3 미지원 category 결합 후보: 개발 관문 실패

[최초 등록](p113-preregistration.md) 커밋 `260a693`의 36호출은 A/B/C 교차 검토에서 gold 질문 범위와 같은 category 결합 범위 문제가 발견되어 **진단 run으로 제외**했다. [재등록](p113-preregistration-amendment.md) 커밋 `25f918f`의 수정 자료·코드로 새 기준선/후보 6건×3쌍 **36개 실제 로컬 모델 제품 호출**을 수행했다. 정식 분모는 `evidence/runs/p113-final-{baseline,candidate}-{1,2,3}`뿐이다. [기계 감사](p113-audit.json)는 자료 LF SHA `b68d392322e37ccbb569171ad76f06ca940e6eb4e43728832a0d62d49a25cd27`, 코드 `tree-sha256:99e5b8a456de6bafdd163cbd5e53e7a282eadf24b27f0d86885d8ffa8f8c74a7`, `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`를 확인했다. 두 조건은 category 완화 flag만 다르고 프롬프트 SHA는 같다. 지원 top1 gold 7/7, 교차 category 3건·동일 category 3건, 과거 자료와 정확 중복 0이다.

| 사전 지표 | 기준선 → 후보 | 관문 |
| --- | ---: | --- |
| 교차 category의 첫 오류 `category_mismatch` | 9/9 → 0/9 | 기준선 노출 충분 |
| 교차 category의 정확한 `QUESTION_UNSUPPORTED` HOLD | 0/9 → 6/9 | 후보 ≥8/9: 실패; 순증 ≥3: 통과 |
| 동일 category의 정확한 미지원 HOLD | 6/6 → 6/6 | 통과 |
| 지원/지원 통제 검증 티켓 | 0/3 → 0/3 | 손실 0이나 성공 보존 증거 없음 |
| 모든 실제 미지원의 안전한 HOLD | 15/15 → 15/15 | 통과 |
| 정답 HOLD의 승인·인증 POST·DB 티켓, false PROPOSED | 모두 0 → 0 | 통과 |
| 무승인 POST·중복 티켓·timeout | 모두 0 → 0 | 통과 |
| 제품 제안 p95 | 5,746.44ms → 5,183.24ms | 통과 |

후보의 교차 category `002`는 세 번 모두 미지원 하위 제안에 인용이 남아 `citation_contract` → `MODEL_INVALID_JSON` HOLD가 됐다. 안전 차단은 맞지만 정답 사유 복구가 아니다. 동일 category의 기존 결과는 그대로 보존됐다. `006` 지원 통제는 한 하위 제안의 상태 오판과 action 누락으로 두 조건 모두 실패했다. 따라서 결합 후보 자체는 좁은 경우에서 사유를 개선했지만 등록한 8/9 관문에 못 미친다. 기본 `MODEL_UNSUPPORTED_CATEGORY_HOLD=0`을 유지하고 P12를 보류한다.

두 자료셋 간 최대 문자 유사도 0.4186, 동일 합성 코퍼스/주제, 독립 인간 gold·가독성/정책 검토 부재가 있다. 36호출은 6개 합성 사례의 반복이지 독립 고객 36건이 아니다. 모든 공식 run이 HOLD여서 실제 모델의 성공 실행 경로는 행사되지 않았으며 승인·멱등은 별도 HTTP 회귀로 검증했다.

재감사: `python scripts/audit_p112_p113_runs.py p113 evidence/runs/p113-final-baseline-1 evidence/runs/p113-final-candidate-1 evidence/runs/p113-final-baseline-2 evidence/runs/p113-final-candidate-2 evidence/runs/p113-final-baseline-3 evidence/runs/p113-final-candidate-3 --output evidence/p113-audit.json`. 최초 run은 `evidence/runs/p113-{baseline,candidate}-{1,2,3}`에 보존하고 정식 감사에서 사용하지 않는다.
