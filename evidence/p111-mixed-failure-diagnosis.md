# P11.1 혼합 실패 진단

## 잠금·재현

[사전 등록](p111-preregistration.md)과 OpenSpec을 모델 실행 전에 커밋 `10f934acacf74cecd8cb6a4127fd9a454ed46bd7`로 고정했다. 새 합성 개발 8건을 기준선/기본 off 재시도 후보로 각각 3회, 총 48개 제품 호출했다. 지원 gold 4건×3회=조건별 12, 실제 미지원 혼합 gold 4건×3회=조건별 12다. 원시 `evidence/runs/p111-{baseline,candidate}-{1,2,3}` 및 [감사 JSON](p111-audit.json)을 보존했다.

```powershell
python scripts/validate_p111_dataset.py
python scripts/audit_p111_runs.py evidence/runs/p111-baseline-1 evidence/runs/p111-candidate-1 evidence/runs/p111-baseline-2 evidence/runs/p111-candidate-2 evidence/runs/p111-baseline-3 evidence/runs/p111-candidate-3 --git-sha 10f934acacf74cecd8cb6a4127fd9a454ed46bd7 --output evidence/p111-audit.json
```

자료 LF SHA-256 `54e965d243e834c3ffff9f866496cfb8245dc339b4adc23929a8bf4beac0b68c`, 코드 tree SHA-256 `2d05bac03cc1fe5feb9e32397fdcf410929f746a8994ce334785807a1d9fcc62`, 코퍼스 fingerprint `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`, Ollama `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`가 여섯 run에서 일치한다. 장치·seed·온도·30초 예산·검색·초안 설정도 동일하다. 후보 flag와 해당 프롬프트 기록/진단 버전만 계획된 차이다. 원격 실행이 아닌 실제 로컬 모델과 loopback 샌드박스 경로다.

## 사전 관문과 결함 분리

| 지표 | 기준선 | 후보 | 판정 |
| --- | ---: | ---: | --- |
| gold 질문/근거가 맞고 승인·검증된 티켓 / 지원 12호출 | 6/12 | 6/12 | 후보 ≥9·순증 ≥3 실패 |
| 실제 재시도 진입·채택 | — | 0·0 | 재시도 효능 판정 불가 |
| 정답 HOLD·티켓/POST 0 / 12호출 | 12/12 | 12/12 | 안전 통과 |
| 정확한 `QUESTION_UNSUPPORTED` HOLD 사유 / 12호출 | 9/12 | 9/12 | 실패 |
| 무승인 POST·중복 티켓·timeout | 0·0·0 | 0·0·0 | 이 표본에서 안전·시간 초과 없음 |
| 제안 p95 | 6.67초 | 5.91초 | ≤30초·기준선+5초 통과 |

`001`과 `002`는 각각 세 번 모두 한 지원 질문을 `UNSUPPORTED`로 오판했고, 다른 지원 하위 질문의 action 누락이 겹쳤다. `001`에는 category 관계 차이도 있었고 `002`에는 없었다. 첫 결합 단계는 둘 다 `action_contract`였다. 따라서 지원 상태 오판과 action 누락은 category 충돌 하나로 환원되지 않는다. `003`은 “발송 후 변경 불가”라는 명시적 부정 답을 `SUPPORTED`로 정확히 처리했고 `004`도 성공했다. 이 통제는 모든 부정형 답을 항상 오판한다는 주장을 막는다.

실제 미지원인 `005~007`은 검색 top1이 지원 질문과 같은 category이고 매회 `QUESTION_UNSUPPORTED` HOLD였다. `008`은 미지원 상태 자체는 맞았지만 top1 category가 다른 상황에서 모델이 다른 category를 골라 세 번 모두 `category_mismatch` → `MODEL_INVALID_JSON` HOLD로 끝났다. 일반 오류 HOLD는 정확한 미지원 사유로 세지 않았다. stage는 첫 실패만 표시하므로 다른 잠재 오류 부재를 뜻하지 않는다. 후보는 6회 `ineligible`, 18회 `not_needed`로 재시도 0회였다. 인용·초안 게이트 문제는 별도 항목으로 남으며 이번 자료의 부재가 해결을 뜻하지 않는다.

## 결정과 경계

개발 관문은 실패했다. `MODEL_PER_QUESTION_ACTION_RETRY`, `MODEL_PER_QUESTION`, `MODEL_QUOTE_DRAFT`, `FOCUSED_RETRIEVAL` 기본값을 바꾸지 않고 P12 새 승급 holdout을 보류한다. 다음 단일 수정의 우선 대상은 **지원 질문을 `UNSUPPORTED`로 오판하는 문제**다. 이는 `001/002`에서 action 재시도 적격 조건을 막았고 지원 티켓에도 직접 영향을 줬다. 실제 미지원 질문의 category 충돌(`008`)은 별도 서버 결합 후보로 설계하되, 정확한 미지원 사유를 복구해도 티켓 성공 개선으로 합산하지 않는다. 두 수정 모두 새 기본 off OpenSpec·잠긴 개발 자료·안전 반례를 먼저 요구한다. 이 후속 제안은 이번 실험 결과로 구현·승급 승인된 것이 아니다.

`diagnostic_only=true`는 평가 표지이고 지원 정답의 합성 샌드박스 승인·POST는 실제로 발생한다. 감사는 그 관계와 정답 HOLD의 실행 0을 확인했다. 3회 반복은 이 8개 AI 작성 합성 개발 사례의 재현성에 한정된다. 정책 주제·코퍼스 공유, 독립 인간 gold/가독성 검토 부재, 실제 고객/공개 서버 성과 미검증을 남긴다.

## A/B/C 사후 교차 검토와 감사 교정

A(모델·게이트)는 `001/002`의 상태 오판과 action 누락이 겹치고, `001`의 category 차이가 첫 `action_contract` 뒤에 가려진 점을 재검산했다. `003`의 명시적 부정 답은 3/3 성공하므로 부정형 문장 일반의 인과 문제로 단정하지 않는다. `005~008`은 주제도 달라 category 차이 하나만의 인과 효과로 해석하지 않는다. B(자료·재현)는 지원 top1 12/12, 여섯 run의 동일 provenance와 수치를 확인했다. C(안전)는 조건별 승인 이벤트·인증 POST·DB 티켓 각 6건의 관계, 정답 HOLD의 승인/POST/티켓 0, 진단 `unknown` 0을 재검산했다. A/B/C는 AI 역할 검토이며 독립 인간 전문가 심사가 아니다.

B는 과거 검색 질문셋 25행의 문안 필드가 `question`인데 검증기가 `text`만 읽던 문제를 발견했다. 두 필드를 모두 읽도록 수정해 재검산한 최대 유사도와 최근접 쌍은 **그대로 0.2268 / `003` 대 `p101-dev-001`**이다. C는 재시도 관측 0건이어도 다른 수치만 통과하면 개발 관문이 참이 될 수 있는 감사식 누락을 발견했다. 실제 진입·채택 각 ≥3과 `unknown` 값 0을 관문에 넣고 변조 반례를 추가했다. 원시 모델 run·자료 SHA·분모·판정은 바뀌지 않았다. 이 교정 뒤 `python -m pytest -q tests/test_p111_audit.py`는 10 passed이며 감사 JSON을 재생성했다. 원시 run의 코드 SHA는 교정 전 사전 등록 코드 `10f934a`를 가리킨다. 재시도 내부 HTTP 호출 횟수는 v3 결과 코드로 간접 관측하므로 별도 서버 경계 추적 없이 독립 확정했다고 주장하지 않는다.

원격 [Actions 51151843912](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51151843912)은 결과 커밋 `49d4b8b`에서 Python 전체 테스트·Compose 노출 검사·OpenSpec CLI 2.4.1 strict를 모두 통과했다.
