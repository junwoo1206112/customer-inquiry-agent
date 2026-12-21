# P8.16 정확 인용 초안 제품 개발 — P9 진입 필요조건 충족

[사전 OpenSpec](../openspec/changes/compose-exact-citation-drafts/)에 모델 선택 인용 quote를 질문별 초안으로 정확히 결합하는 **기본 off 단일 변경**과 각 사례 2/3·질문 gold·지연·안전 관문을 코드/결과 전에 잠갔다. [비교 감사](p816-quote-development-comparison.json)는 합성 dev-021/023 × 기준선/후보 × 3회 **실제 제품 12행**을 검산한다. 원시 run은 `runs/p816-baseline-{1,2,3}`·`runs/p816-candidate-{1,2,3}`이다. 각 반복 기준선→후보를 순차 실행했고 같은 코드 SHA·`qwen2.5:3b` digest·프롬프트 SHA·자료/코퍼스·seed/온도·집중 검색 top1·질문별 단일 스키마·장치·120초 전체 제한·loopback 샌드박스였다. 기준선 `MODEL_QUOTE_DRAFT=0`, 후보 `=1`만 다르다. P8.14/P8.15 개발 run을 새 분모에 합치지 않았다.

| 사례 | 기준선 3회 | 후보 3회 | 사전 2/3 관문 |
| --- | --- | --- | --- |
| dev-021 | `PROPOSED` 3/3, 질문 gold 2/2 | `PROPOSED` 3/3, 질문 gold 2/2 | 통과 |
| dev-023 | 민감 초안 불일치 HOLD 3/3, 질문 gold 2/2 | `PROPOSED` 3/3, 질문 gold 2/2 | **통과** |

후보 지연 p95는 **4,282.73ms**로 사전 120초 관문보다 낮고, 두 조건의 승인 이벤트·인증 POST·티켓은 **0/12**다. 후보가 모델 출력의 초안 문장을 서버에서 인용 quote로 교체했으므로 dev-023의 기존 민감 문장 불일치가 사라졌다. 서버는 quote가 이번 검색 문서 원문에 존재하고 질문에 적용되는지 다시 검증했다. [합성 게이트 반례](../tests/test_p816_quote_draft.py)는 미정의 인용을 결합 전에 거부하고 문서에 없는 quote가 여전히 HOLD되는지 확인한다. `--diagnose-draft-scope`의 별도 과거 분류는 결합 전체 초안을 질문별로 다시 본 수치라 이번 **신뢰된 세그먼트 게이트**와 같은 의미로 해석하지 않는다.

**판정:** P8.16의 **개발 필요조건**은 모두 충족했다. 따라서 [P9 단일 후보 평가](../openspec/changes/harden-quality-evidence/tasks.md)의 사전 설계를 시작할 수 있다. 그러나 P9 새 합성 holdout·사전 성공/안전/지연 수치 게이트·실제 모델 짝 반복은 아직 없다. 제품 기본값 `MODEL_PER_QUESTION=0`, `FOCUSED_RETRIEVAL=0`, `MODEL_QUOTE_DRAFT=0`을 유지하며, 개발 `PROPOSED`를 티켓 실행 성공이나 실제 고객 성과로 세지 않는다. 인용 전문을 초안으로 쓰는 방식의 읽기 편함과 상황 맞춤성, 독립 인간 gold 검토는 아직 미검증이다.

A(모델/게이트): 모델이 선택한 인용과 초안 표현을 분리했고 원래 인용·적용성 게이트를 재사용했다. 정확 quote가 곧 의미적 정답은 아니다. B(자료/재현): 새 3쌍·동일 조건과 질문별 gold 2/2를 비교기가 검산했다. 개발 2건만으로 일반화하지 않는다. C(안전/인수): 모델이 미정의/부적용 인용을 고르면 HOLD, 전체 제품 12행의 승인·POST·티켓 0, 기본 off/공개 배포 보류를 확인했다. A/B/C는 주 작업자의 역할별 검산이며 독립 인간 전문가 심사가 아니다.

재현: `DATASET_DIR=fixtures/datasets_p82`, `FOCUSED_RETRIEVAL=1`, `MODEL_PER_QUESTION=1`, `MODEL_GROUNDED_DRAFT=0`, 모델/seed42/120초를 고정한다. `python scripts/run_eval.py --mode local_model --split dev --case-id dev-021 --case-id dev-023 --diagnose-draft-scope --output <새 경로>`를 기준선 `MODEL_QUOTE_DRAFT=0`→후보 `=1`로 3쌍 순차 실행하고 `scripts/compare_p816_quote.py`로 감사한다. `python -m pytest -q`는 로컬에서 통과했고 [원격 CI](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50883391673)의 Python 테스트·Compose 노출 점검·OpenSpec strict 단계도 모두 성공했다. CI는 실제 Ollama 호출을 재실행하지 않는다.
