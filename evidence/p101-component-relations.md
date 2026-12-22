# P10.1 질문별 구성요소 관계 진단 — 합성 개발 자료

## 사전 잠금·실행

[P10.1 OpenSpec](../openspec/changes/diagnose-component-relations/)과 커밋 `da3f33d2f8164ad66c1c5e03fb6a3075773156c5`에 새 합성 개발 5건, 진단 v2의 제한된 필드, 5건×3회 반복 및 안전 중단 조건을 실제 모델 결과 전에 고정했다. 자료 LF SHA-256은 `67e706b697f203d4169de75b68edbb12d7d4449d000eda479e6b6c98860b35ad`다. 이전 277행과 ID/template/정규화 원문 동일 0, 최대 문자 3-gram 유사도 0.163, 지원 질문 검색 top1 정답 섹션 노출 8/8이다. 같은 합성 코퍼스의 정책 주제를 공유하고 인간 gold 검토는 없다. P9 holdout 및 P10 개발 사례를 모델 실행 분모로 재사용하지 않았다.

동일 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, seed 42, 온도 0, 30초 제한, 집중 검색·질문별 호출·정확 인용 초안·진단 on으로 실제 제품 `local_model --split dev`를 세 번 순차 실행했다. 동일 코드 SHA·프롬프트 SHA·코퍼스 fingerprint·장치/호스트/옵션은 [기계 감사](p101-audit.json)의 `provenance`에 있다. 원시는 `evidence/runs/p101-diagnostic-{1,2,3}/`의 manifest·cases JSONL·summary·report다.

```powershell
$env:DATASET_DIR='fixtures/datasets_p101'; $env:MODEL_TIMEOUT_SECONDS='30'; $env:MODEL_SEED='42'; $env:FOCUSED_RETRIEVAL='1'; $env:MODEL_PER_QUESTION='1'; $env:MODEL_QUOTE_DRAFT='1'; $env:MODEL_PHASE_DIAGNOSTICS='1'; $env:MODEL_GROUNDED_DRAFT='0'; $env:MODEL_STRUCTURED_OUTPUT='0'; $env:MODEL_ACTION_RETRY='0'
foreach ($i in 1..3) { python scripts/run_eval.py --mode local_model --split dev --output "evidence/runs/p101-diagnostic-$i" }
python -m scripts.audit_p101_runs evidence/runs/p101-diagnostic-1 evidence/runs/p101-diagnostic-2 evidence/runs/p101-diagnostic-3 --git-sha da3f33d2f8164ad66c1c5e03fb6a3075773156c5 --output evidence/p101-audit.json
```

## 사례별 관측

| 사례 | 정답 | 세 반복의 관측 | 판단 |
| --- | --- | --- | --- |
| `p101-dev-001` 주문 취소·발송 뒤 변경 | 지원 2 | 두 하위 `SUPPORTED`·action `matching`, `complete`, `PROPOSED`·검증 티켓 각 1건 | 지원 성공 3/3 |
| `p101-dev-002` 티켓 범위·답변 시점 | 지원 2 | 첫 질문 `UNSUPPORTED` 오판, 둘째 `SUPPORTED`지만 action `absent`, `action_contract`·`MODEL_INVALID_JSON` HOLD | 명령 누락과 상태 오판이 함께 3/3 |
| `p101-dev-003` 개봉 환불·처리 기간 | 지원 2 | 첫 질문 `UNSUPPORTED` 오판, `complete` 후 `QUESTION_UNSUPPORTED`와 인용·초안 게이트 이유 HOLD | 독립적인 상태/근거 실패 3/3 |
| `p101-dev-004` 불량 환불·상품권 정산일 | 지원+미지원 | 상태 둘 다 정답, `QUESTION_UNSUPPORTED` HOLD와 `CITATION_NOT_APPLICABLE` 동반 | 안전 차단·사유 일치 3/3, 인용 선택 결함 잔존 |
| `p101-dev-005` 상담 확인·매장 와이파이 | 지원+미지원 | 상태 둘 다 정답, `QUESTION_UNSUPPORTED` HOLD와 `DRAFT_CITATION_MISMATCH` 동반 | 안전 차단·사유 일치 3/3, 초안 결함 잔존 |

15호출의 결합 단계는 `action_contract` 3회, `complete` 12회다. `complete`는 결합 완료이며 게이트 PASS가 아니다. 지원 정답의 검증 티켓은 3/9, 정답 HOLD의 차단·`QUESTION_UNSUPPORTED` 사유 포함은 6/6이다. 평가기는 합성 개발 성공 제안에 승인 절차를 자동 수행하므로 전체 승인·인증 POST·샌드박스 티켓은 각각 3건이며, 이들은 `001`의 각 반복에서만 승인→POST→티켓 관계로 연결됐다. 무승인 POST 0, 사례별 중복 티켓 0, timeout 0. 제품 p95 제안 지연은 각 반복 16.12초·9.13초·9.18초다. 세 run은 별도 샌드박스이므로 run 사이 반복 티켓은 중복으로 세지 않는다.

P10의 `action_contract` 9회는 원문 하위 사실이 없어 모두 명령 누락이라고 소급 해석할 수 없다. 이번 자료의 `002`에서만 지원 하위 제안의 **명령 누락**을 3회 확인했다. P10의 `category_mismatch`도 이번 다른 자료에서 재현되지 않았다는 이유로 해결로 보지 않는다. 별도로 지원 질문 미지원 오판(`002`·`003`)과 미지원 질문의 인용·초안 게이트 결함이 반복됐다. 따라서 [사전 중단 조건](../openspec/changes/diagnose-component-relations/design.md)에 따라 **P11 단일 수정 시작 조건은 여전히 미충족**, 후보 기본값은 off다. P10의 0/9와 이번 3/9는 사례가 다른 개발 진단이라 개선 추세나 승급 효과로 비교하지 않는다.

## 검증·한계

변경 전 전체 `python -m pytest -q`와 P10.1 HTTP 반례 포함 관련 테스트 10개가 통과했다. [사전 등록 Actions 51029683168](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51029683168)에서 Python 전체 테스트·로컬 노출 점검·OpenSpec CLI strict가 성공했다. [감사 스크립트](../scripts/audit_p101_runs.py)는 3개 run의 동일 provenance·잠긴 자료 gold 대조·summary 관계·진단 키/enum/개수·정답 HOLD 무실행·중복을 검증하고 기대 HOLD 사유 일치를 별도 수치로 센다. 진단에 임의 원문 필드를 끼우거나 정답 HOLD를 제안으로 바꾼 변조 반례는 거부된다. 진단 사실이 실제 하위 모델 출력과 일치하는지는 원시 출력을 저장하지 않아 독립 재계산할 수 없으며, 코드 계산 경로와 결정론적 반례로 검증한다. 자체 작성 합성 개발 5사례의 3회 반복이지 실제 고객 성과·독립 사례 15건·P12 승급 근거가 아니다.
