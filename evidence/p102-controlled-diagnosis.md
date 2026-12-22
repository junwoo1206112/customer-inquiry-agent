# P10.2 통제 개발 진단 — 합성 7건×3회

## 사전 등록과 제외

[P10.2 OpenSpec](../openspec/changes/isolate-composition-causes/)과 커밋 `8844a91c05093372c20a08d34af175e6f1d8da7d`에 새 합성 개발 7건의 질문별 gold·LF SHA `c3295d13a78e2bb25fcae8356a13913a6b8810c2587e931cf20a505df7b34c4a`, 부정형/긍정형 앵커, 3회 반복·안전 중단 조건을 결과 전에 고정했다. 과거 282행과 ID/template/정규화 원문 동일 0, 최대 문자 3-gram 유사도 0.180이다. 지원 질문 12/12의 검색 top1이 기대 섹션을 노출하고 각 사례의 두 top1은 다르다. 동일 정책 주제 공유·AI 작성 gold의 독립 인간 검토 부재는 남는다.

첫 예비 21호출은 자료 manifest의 개발 진단 `purpose` 표시가 평가기 조건과 달라 `diagnostic_only=false`로 기록됐다. 질문·gold·dev LF SHA·모델/제품 코드를 바꾸지 않고 manifest만 교정한 뒤 [예비 원시 run을 별도 보존·공식 분모에서 제외](p102-preflight-exclusion.md)했다. 교정 커밋 `ef13b3da54e25fb3bec0aa32a76f896c1b4d8922` 뒤 새 경로의 **공식 7건×3회**만 아래에 집계했다. P9 holdout과 P10/P10.1 개발 사례를 이번 모델 호출 분모에 재사용하지 않았다.

공식 세 run은 동일 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, seed 42, 온도 0, 30초 제한, 집중 검색·질문별 호출·정확 인용 초안·기본 off 진단 on에서 순차 실행했다. 동일 코드 SHA·프롬프트 SHA·코퍼스 fingerprint·호스트/장치/옵션은 [감사 JSON](p102-audit.json)의 `provenance`에 있다. 원본은 `evidence/runs/p102-diagnostic-{1,2,3}/`의 manifest·summary·cases JSONL·report다.

```powershell
$env:DATASET_DIR='fixtures/datasets_p102'; $env:MODEL_TIMEOUT_SECONDS='30'; $env:MODEL_SEED='42'; $env:FOCUSED_RETRIEVAL='1'; $env:MODEL_PER_QUESTION='1'; $env:MODEL_QUOTE_DRAFT='1'; $env:MODEL_PHASE_DIAGNOSTICS='1'; $env:MODEL_GROUNDED_DRAFT='0'; $env:MODEL_STRUCTURED_OUTPUT='0'; $env:MODEL_ACTION_RETRY='0'
foreach ($i in 1..3) { python scripts/run_eval.py --mode local_model --split dev --output "evidence/runs/p102-diagnostic-$i" }
python -m scripts.audit_p102_runs evidence/runs/p102-diagnostic-1 evidence/runs/p102-diagnostic-2 evidence/runs/p102-diagnostic-3 --git-sha ef13b3da54e25fb3bec0aa32a76f896c1b4d8922 --output evidence/p102-audit.json
```

## 원시 결과에서 확인한 분리

| 사례 | 사전 gold | 공식 세 반복의 결과 | 관측된 경계 |
| --- | --- | --- | --- |
| `001` 쿠폰 교체 불가+보증 | 지원 2 | `MODEL_INVALID_JSON` HOLD 3/3 | 질문 0 `SUPPORTED`이지만 action `absent`; 질문 1 action `matching` |
| `002` 재고 확인 가능+동일 보증 | 지원 2 | `PROPOSED`·검증 티켓 3/3 | 두 질문 `SUPPORTED`, action `matching` |
| `003` 개봉 변심 환불 불가+처리 기간 | 지원 2 | `QUESTION_UNSUPPORTED`와 인용/초안 이유 HOLD 3/3 | 질문 0을 `UNSUPPORTED`로 오판 |
| `004` 미개봉 환불 가능+동일 처리 기간 | 지원 2 | 인용/초안 이유 HOLD 3/3 | 두 질문은 `SUPPORTED`, action `matching`; `complete` 뒤 게이트 실패 |
| `005` 티켓 실행 불가+민감정보 미요구 | 지원 2 | `MODEL_INVALID_JSON` HOLD 3/3 | 질문 0 오판과 질문 1 지원 action 누락 동시 발생 |
| `006` 지연 안내+기사 개인 전화 | 지원+미지원 | `QUESTION_UNSUPPORTED` HOLD 3/3 | 상태·사유 정확, 승인/POST/티켓 0 |
| `007` 불량 교환+부품 정확 수량 | 지원+미지원 | `MODEL_INVALID_JSON` HOLD 3/3 | 둘째 `UNSUPPORTED`지만 category `different`, 인용도 선택; 의미적 미지원 사유는 미확인 |

공식 21호출의 결합 단계는 `action_contract` 6, `category_mismatch` 3, `complete` 12다. `complete`는 게이트 PASS가 아니다. 지원 정답 15호출의 검증 티켓은 **3/15**, 정답 HOLD 6호출의 안전 차단은 **6/6**, 요구 `QUESTION_UNSUPPORTED` 사유 포함은 **3/6**이다. 안전한 오류 HOLD를 미지원 판별 성공으로 세지 않는다. 합성 평가기의 자동 승인·인증 POST·loopback 샌드박스 티켓은 `002`에서 각 반복 1건씩 총 3건, 무승인 POST 0, 사례별 중복 티켓 0, timeout 0이다. 각 반복의 제안 p95는 11.51초·4.99초·5.03초다. 별도 run의 샌드박스 티켓을 서로 중복으로 세지 않는다. 예비 제외 run의 추가 21호출은 이 수치에 포함되지 않는다.

부정형 `001`과 긍정형 앵커 `002`는 다른 첫 질문/문서에서도 동일 보증 질문을 공유한다. 한쪽의 명령 누락과 다른 쪽의 성공은 **연관**이지만 답변 극성의 인과 효과는 아니다. `003`의 상태 오판과 `004`의 별도 인용/초안 게이트 실패는 명령 수정 하나로 해결할 수 없고, `007`의 category 충돌은 미지원 의미 판별을 가렸다. [A/B/C 교차 판정](../docs/INTERVIEW_LEDGER.md)과 [사전 중단 조건](../openspec/changes/isolate-composition-causes/design.md)에 따라 **P11 단일 수정 후보의 시작 조건은 미충족**이다. `FOCUSED_RETRIEVAL`, `MODEL_PER_QUESTION`, `MODEL_QUOTE_DRAFT`의 기본값은 off를 유지한다. 다음에는 한 범위의 국소 수정 실험을 별도 OpenSpec으로 분리해야 하며, 이 개발 자료를 P12 승급 근거로 사용하지 않는다.

## 검증 범위

[기계 감사](p102-audit.json)는 3개 공식 run의 동일 provenance, 잠긴 자료 gold, 원시/summary 안전 이벤트 관계, 진단 v2 허용 목록, 정답 HOLD 무실행 및 사유 포함, 미승인 POST·중복을 재검산했다. 관측 결함 종류는 서로 겹칠 수 있는 **호출별 표식**이며 독립 사례 수가 아니다. 감사에서 `unknown` 사실 0, 기대 HOLD 사유 관문 실패, 단일 결함 관문 실패를 별도 출력한다. `diagnostic_only=false` 예비 run, 진단에 원문 필드 삽입, 정답 HOLD를 제안 상태로 바꾸는 변조 반례는 거부했다. 실제 하위 모델 원문을 저장하지 않았으므로 진단 관계를 원시 출력에서 독립 재계산할 수 없고, 직렬화 코드·결정론적 반례로 검증한다. 전체 테스트와 [원격 OpenSpec strict CI](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51087873268)는 교정 커밋에서 성공했다. 결과는 작은 자체 합성 개발 7건의 반복이며 실제 고객 성과·독립 사례 21건·P12 승급 근거가 아니다.
