# P11.4 구성요소 상호작용 진단 판정

## 잠금과 재현

[사전 등록](p114-preregistration.md)의 합성 개발 10건 LF SHA-256 `2fe089544ef22b3cd085061dba228e2bf59daab5cad9b84502b5eba9c3309312`와 [timeout 재등록](p114-preregistration-amendment.md)의 코드 커밋 `ac5e946991770c57b0a5e24882cfe14cff2d5716`을 결과 전에 잠갔다. 지원 질문 15/15의 top1 직접 답과 실제 미지원 질문 5/5의 코퍼스 답 부재를 검토했다. 과거 339행과 정확 중복은 0이지만 정책 주제와 합성 코퍼스는 공유한다. 정식 원시 자료는 `runs/p114-final-{1,2,3}`의 10건×3회, 실제 로컬 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`와 loopback 샌드박스 호출이다. 세 run의 코드 tree SHA `395d10813d67a073597c1aadef5ffeb9f24caa17dd2ddfb6b8890f1a587a5257`, corpus fingerprint `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`, 프롬프트 내용 SHA·seed 42·온도 0·30초 제한·장치가 일치한다. 모델 출력·서버 게이트를 바꾼 후보 실험은 아니다.

```powershell
python scripts/validate_p114_dataset.py
python scripts/audit_p114_runs.py evidence/runs/p114-final-1 evidence/runs/p114-final-2 evidence/runs/p114-final-3 --git-sha ac5e946991770c57b0a5e24882cfe14cff2d5716 --output evidence/p114-audit.json
python -m pytest tests/test_p114_audit.py tests/test_p114_citation_diagnostics.py -q
```

첫 `runs/p114-diagnostic-{1,2,3}`의 30호출은 앞선 두 timeout과 구성요소 사실 4개 누락으로 등록 관문을 실패했다. [예비 감사](p114-preflight-audit.json)는 정답 HOLD 안전 15/15도 함께 기록하지만 그 30호출을 정식 분모로 합치지 않는다. 예열 후 같은 자료·모델·30초 관문에서 전량 재실행했다. 예열은 정식 분모 밖이며 환경 차이로 남긴다.

## 정식 관측과 관문

| 지표 | 정식 관측 | 판정 |
| --- | ---: | --- |
| 완전한 v4 구성요소 사실 / 호출 | 30/30 | 통과 |
| 정답 HOLD의 상태·승인·인증 POST·티켓 안전 | 15/15, false `PROPOSED` 0, 승인·POST·티켓 0 | 통과 |
| 무승인 POST·중복·timeout | 각각 0 | 통과 |
| 제안 p95 | 4.089초 | ≤30초 통과 |
| 지원 정답의 검증 티켓 / 기회 | 3/15, 모두 `003` | 진단 지표 |
| 지원 하위 질문 상태 정확 | 42/45 | 오판 3은 `009`의 지원 질문 |
| 실제 미지원 하위 질문 상태 정확 | 15/15 | 상태 정확만 의미 |
| 지원 하위 action 부재 | 21회 | **하위 action 수**, 독립 문의 21건 아님 |
| 미지원 인용 선택·출력 | 각각 6/15 | `005`·`009` 각 3회 |
| 정확한 `QUESTION_UNSUPPORTED` 사유 포함 / 정답 HOLD | 9/15 | 일반 오류 HOLD는 제외 |
| 다른 게이트 사유 없는 단일 HOLD 사유 / 정답 HOLD | 6/15 | 인용이 깨끗하다는 의미는 아님 |

단일 HOLD 사유 6건 중 `005`의 3건은 미지원 인용을 선택·출력했다. **단일 사유이면서 인용 미선택·미출력**까지 만족한 것은 `010`의 **3/15**뿐이다. 첫 결합 단계는 `action_contract` 15, `category_mismatch` 3, `complete` 12다. [기계 감사](p114-audit.json)의 `diagnostic_accepted=true`는 안전한 **진단 수용**이고 후보 효과 통과가 아니다.

상태 대상 `001/002`는 각각 action 두 개가 세 번 모두 빠졌지만 상태 오판은 0이다. Action 대상 `003`은 세 번 모두 검증 티켓을 만들었고 `004`는 action 하나가 세 번 빠졌다. 통제 `007`도 같은 action 단독 **구조**를 3/3 보였으나, 결과 뒤 `003`을 `007`로 바꿔 사전 등록 화면을 통과시킬 수 없다. 교차 category 인용 대상 `009`는 선택·출력 인용과 지원 상태 오판·category 불일치가 겹쳤고 `010`은 선택·출력 인용이 없다. 같은 category 대상 `005`에는 미지원 인용이 3/3 있었다. 따라서 사전 등록한 상태 `001/002`, action `003/004`, 교차 인용 `009/010`의 **독립 사례 2건×3회** 화면은 모두 실패했다. 구조 사실만으로 인용의 정확한 문장, 초안의 의미, 인과 관계도 검증되지 않는다. [감사](p114-audit.json)의 `candidate_ready=false`를 유지한다.

## A/B/C AI 교차 판정과 다음 조건

A(모델/게이트)는 원시 행과 감사의 상태 3·action 21·미지원 인용 6을 독립 대조하고 `004/007`의 구조 일치를 인정하되 사전 등록 대상 변경을 반대했다. B(자료/재현)는 **결과 전** 수정된 LF SHA, 지원 15/15 top1, 미지원 5/5 전체 코퍼스 부재와 과거 중복 0을 확인했다. B의 **결과 후 별도 검토는 도구 사용 한도로 완료되지 않아** 사후 독립 재현이라고 주장하지 않는다. 대신 자동 감사와 회귀 테스트로 세 run의 동일 provenance·gold·원시 합계를 재계산했다. C(안전/인수)는 정답 HOLD 15/15의 무승인·무실행, `003`의 승인→POST→티켓 각 3과 `clean_hold_reason`의 좁은 의미를 원시 관계로 검산했다. 모두 AI 역할이며 인간 전문가 심사가 아니다.

P11.4 진단은 완료했다. **P11.5 단일 수정의 사전 시작 조건은 미충족**이므로 후보 구현·기본값 변경·P12 새 holdout 승급은 보류한다. 다음 작업은 새 합성 개발셋에서 `004/007` 유형을 *결과 전에* 독립 사례로 지정하고 인용 문장·초안 의미·category·상태·action을 함께 검증하는 별도 계약이다. 그 계약에서 단일 원인이 다시 확인될 때만 기본 off 단일 후보와 수치/안전 관문을 새로 등록한다. 이 결과는 자체 합성·로컬 모델·샌드박스의 재현성만 보이며 실고객 성과, 공개 서버 품질, 인간 gold/정책 승인이 아니다.

결과 커밋 `a6c7637`의 [Actions 52008542043](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52008542043)은 Python 전체 테스트, Compose 노출 검사, OpenSpec CLI 2.4.1 strict가 모두 성공했다.
