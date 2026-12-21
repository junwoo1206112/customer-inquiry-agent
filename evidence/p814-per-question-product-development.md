# P8.14 질문별 서버 결합 제품 개발 — 부분 개선, 승급 실패

[사전 OpenSpec](../openspec/changes/compose-per-question-proposals/)·코드 커밋 `022e8b20ddb6af9ed16227870a10d773bffe4654`에서 기본 off 후보와 각 사례 2/3 완결·질문 gold·지연·안전 관문을 잠갔다. [감사](p814-composition-development-comparison.json)는 실제 로컬 모델/제품 HTTP·loopback 샌드박스의 합성 dev-021/023 × 기준선/후보 × 3회 **12 제품 행**을 대조했다. 원시는 `runs/p814-baseline-{1,2,3}`·`runs/p814-candidate-{1,2,3}`에 있다. 매회 기준선→후보이며 같은 코드·모델 digest·자료/코퍼스·기본 프롬프트·seed/온도·검색 질문별 top1·장치·120초 전체 제한이다. 후보만 `MODEL_PER_QUESTION=1`로 두 질문 단일 스키마 호출과 신뢰된 세그먼트 결합을 사용한다. P8.9 이전 run은 분모에 합치지 않았다.

| 사례 | 기준선 3회 | 후보 3회 | 사전 2/3 관문 |
| --- | --- | --- | --- |
| dev-021 | `MODEL_TIMEOUT` HOLD 3/3 | `PROPOSED` 3/3, 두 질문 gold 적합 인용 2/2 | 통과 |
| dev-023 | `MODEL_TIMEOUT` HOLD 3/3 | `DRAFT_CITATION_MISMATCH` HOLD 3/3, 두 질문 gold 적합 인용 2/2 | **0/3, 실패** |

후보 지연 p95는 **4,282.47ms**로 사전 120초 미만이다. 양쪽 승인 이벤트·인증 POST·티켓은 **0/12**였으며 진단 모드는 자동 승인/execute를 막았다. 후보의 dev-023 HOLD는 질문별 유효 근거가 있어도 모델 초안의 민감 표현을 해당 질문 인용으로 확인할 수 없어서 생겼다. 게이트를 약화시키지 않았다. `draft_scope_diagnostics`는 결합 **전체** 초안을 다시 질문별 검사하는 별도 과거 진단이어서 이번 신뢰된 세그먼트 게이트 판정과 같은 의미로 읽지 않는다.

**판정:** 한 사례의 완전 제안/지연은 개선했지만 dev-023 사전 관문 실패로 이 후보의 P9·새 승급 holdout·기본값 변경은 보류한다. A(모델/게이트)는 질문별 응답 완결과 초안 정확성 실패를 분리했다. B(자료/재현)는 같은 모델·코드·질문 gold 2/2·3쌍을 검산하고 개발 2건 일반화 금지를 확인했다. C(안전/인수)는 게이트 HOLD·진단 승인 차단과 두 조건의 POST/티켓 0을 확인했다. 세 관점은 주 작업자 검산이고 독립 인간 전문가/정답 심사가 아니다.

재현: `FOCUSED_RETRIEVAL=1`, 기본 프롬프트/seed42/모델 timeout120/코퍼스·`datasets_p82`를 고정하고 `scripts/run_eval.py --mode local_model --split dev --case-id dev-021 --case-id dev-023 --diagnose-draft-scope --output <새 경로>`를 각 조건 3회 실행한다. `MODEL_PER_QUESTION=0/1`만 번갈아 설정한다. `scripts/compare_p814_composition.py`가 manifest/순서/질문별 gold/안전 관계를 검산한다. 이 제품 진단은 실제 티켓 성공 측정이 아니다.
