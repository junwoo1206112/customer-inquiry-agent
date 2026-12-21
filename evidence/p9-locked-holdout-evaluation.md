# P9 새 잠긴 합성 holdout 짝 평가

**사전 등록:** [OpenSpec](../openspec/changes/evaluate-locked-p9-candidate/)과 새 [자료 manifest](../fixtures/datasets_p9/manifest.json)를 실제 모델 결과 전에 커밋 `5233e198c596ca627ff75893c93d2e2072d6395d`로 고정했다. holdout LF SHA-256은 `2e0c8505a09b7ec52252dd8cfe7e48b4fbcd485db4ddd7a479dbe407a581f53c`다. 이전 합성 자료 293행과 ID/template/정규화 원문 동일 0, 최대 문자 3-gram 유사도 0.230이었다. 그러나 코퍼스 정책 주제는 공유된다. AI 작성 정답에 독립 인간 검토는 없다.

**실행:** 같은 고정 커밋·코드 트리 SHA `tree-sha256:0dc899863532ba1c8516008beccd681521e61747a0d7d0866be7a2f7f91fa137`, `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, seed 42/온도 0, 같은 호스트·코퍼스·prompt 내용 SHA, 30초 전체 모델 제한, 실제 loopback 샌드박스 HTTP에서 기준선→후보 2쌍을 순차 실행했다. 원시 run은 `runs/p9-baseline-1`, `runs/p9-candidate-1`, `runs/p9-baseline-2`, `runs/p9-candidate-2`이며 [기계 감사](p9-locked-comparison.json)가 manifest·JSONL·summary·검색 스냅샷·질문 gold·승인/POST/DB 티켓 관계를 대조한다. 네 run 총 16개 제품 호출이다. 기준선 세 플래그 0, 후보 `FOCUSED_RETRIEVAL=1`, `MODEL_PER_QUESTION=1`, `MODEL_QUOTE_DRAFT=1`의 고정 묶음이다.

| 반복 | 기준선 검증 티켓/지원 3건 | 후보 검증 티켓/지원 3건 | 후보 정답 HOLD | 기준선/후보 timeout | 제안 p95 기준선→후보 |
| --- | ---: | ---: | --- | ---: | ---: |
| 1 | 0/3 | 2/3 | HOLD·승인/POST/티켓 0 | 2→0 | 30.21초→3.86초 |
| 2 | 0/3 | 2/3 | HOLD·승인/POST/티켓 0 | 2→0 | 30.21초→3.45초 |

후보 성공은 매 반복 `p9-hold-002`(교환), `p9-hold-003`(배송)이며 각각 두 질문의 정답 인용 2/2, 승인 1·인증 POST 1·DB 티켓 1·후속 GET 검증 1이었다. 두 반복 합계 후보 승인/인증 POST/티켓 각 4, 기준선 각 0, 무승인 POST·중복 티켓 각 0이다. **사전 등록한 기계적 승급 관문은 두 반복 모두 통과**했다. 이 수치는 자기 작성 합성 4건×2회에 한정한다.

**교차 검토와 기본값 판정:** 후보의 지원 `p9-hold-001`은 두 반복 모두 `MODEL_INVALID_JSON` HOLD였다. 정답 HOLD `p9-hold-004`도 두 반복 모두 `MODEL_INVALID_JSON`으로 보류됐다. 따라서 정답 HOLD의 **차단은 확인**했으나, 미지원 질문을 정확히 분류했다는 증거는 없다. 후보가 지원 사례의 1/3을 놓친 결합 오류의 상세 원인도 저장된 제안이 없어 미확정이다. 원시 결과를 본 뒤 사전 게이트를 바꾸지 않고, 기계적 `promote=true`와 별도로 **제품 기본값은 계속 off**로 권장한다. 다음 단계는 개발용 새 사례에서 결합 오류를 원문 비저장 진단으로 분리하고, 정답 HOLD의 사유 정확도·인용 전문 초안 가독성을 별도 사전 등록한 자료에서 확인하는 것이다. 이번 holdout을 그 수정의 튜닝 자료로 재사용하지 않는다.

A(모델/게이트): 성공 4건의 질문별 정답 인용과 검증 티켓을 확인했으나 `MODEL_INVALID_JSON` 두 유형은 안전한 차단과 의미적 판단을 구분해야 한다. B(자료/재현): 2쌍 모두 동일 SHA/digest/코퍼스·순서이며 정책 주제의 의미 중복과 작은 표본을 한계로 둔다. C(안전/인수): 정답 HOLD 승인/POST/티켓 0, 전체 무승인 POST/중복 0, 기본 off와 공개 실행 미배포를 확인했다. 이 A/B/C는 주 작업자의 AI 역할별 검산이며 독립 전문가 검토가 아니다.

재현: `DATASET_DIR=fixtures/datasets_p9`, `MODEL_TIMEOUT_SECONDS=30`, `MODEL_SEED=42`, `MODEL_GROUNDED_DRAFT=0`, `MODEL_STRUCTURED_OUTPUT=0`, `MODEL_ACTION_RETRY=0`을 고정한다. 각 반복마다 세 후보 플래그 0으로 `python scripts/run_eval.py --mode local_model --split holdout --output evidence/runs/p9-baseline-N`, 이어 세 플래그 1로 같은 명령의 `p9-candidate-N`을 실행한다. `python scripts/compare_p9_locked.py evidence/runs/p9-baseline-1 evidence/runs/p9-baseline-2 --candidate evidence/runs/p9-candidate-1 evidence/runs/p9-candidate-2 --output evidence/p9-locked-comparison.json`으로 감사한다. 고유 출력 경로를 써야 자동 suffix로 기존 결과와 섞이지 않는다. 로컬 Ollama 평가는 CI에서 재실행하지 않는다.

검증: 로컬 `python -m pytest -q`, `python -m ruff check scripts/compare_p9_locked.py scripts/validate_openspec.py` 성공. 결과 커밋 `b929e20ff4af68dde73866d3286be047876d6dd7`의 [원격 CI](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50921052490)에서 Python 테스트·Compose 노출 점검·OpenSpec strict 모두 성공했다. CI는 실제 Ollama 평가를 재실행하지 않았다.
