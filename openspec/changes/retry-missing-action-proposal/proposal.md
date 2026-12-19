# Change: Retry an actionless model proposal once

## Why

Q1은 `ticket_action: null`을 HOLD로 정확히 드러냈지만 실제 `qwen2.5:3b` 개발셋 20건에서 그 이유가 9건이었다. 모델에 명령 제안을 다시 요청하면 완결 가능성이 있는지, 승인·근거 경계를 유지하면서 검증한다. 이전 공개 holdout은 후보 선택에 사용하지 않는다.

## What changes

- 유일한 첫 게이트 이유가 `NO_TICKET_ACTION`인 경우에만 같은 서버 질문·검색 스냅샷으로 모델에 **새 제안 전체**를 최대 1회 다시 요청한다. 첫 응답의 필드를 두 번째 응답과 합치지 않는다.
- 두 번째 응답 전체를 기존 게이트에서 다시 검증한다. 결과가 오류 또는 HOLD이면 최종 상태는 HOLD다. 기존 사람 승인·해시·도구 경계는 유지한다.
- 재호출은 설정으로 켜고 끄며, baseline과 후보를 같은 코드·모델 digest·새 잠긴 합성 holdout에서 짝지어 비교한다. 호출 횟수·오류·지연·프롬프트 내용을 manifest/감사 증거로 추적한다.

## Out of scope

- 모델 출력으로 URL·HTTP를 직접 호출하거나 서버가 `create_ticket`을 만들어 넣는 일
- HOLD 자동 승인, 기존 승인 재사용, 실제 고객 자료·실무 시스템, 공개 실행 서버
- 기존 2026-12-15 holdout 재평가를 새 성능으로 포장하는 일

## Impact

`app/providers.py`, `app/service.py`, `app/config.py`, 평가 manifest와 runner, 새 합성 holdout 및 테스트를 변경한다. 재시도 설정을 끈 baseline은 Q1 동작을 유지한다. 저장된 기존 제안은 변경하지 않는다.

## Risks and response

| 위험 | 대응 |
|---|---|
| 두 번째 출력이 잘못된 인용·질문·명령으로 안전을 약화 | 전체 게이트 재실행, 실패는 HOLD, POST 0 |
| 재시도가 지연·타임아웃을 늘림 | 첫 호출 뒤 최대 15초 추가, 총 최대 135초, 호출별 지연·오류 기록 및 승급 판정에 포함 |
| 작은 합성 평가의 우연한 개선 | 사전 잠긴 새 holdout에서 paired 기준선/후보 1회씩, 분모·전환 사례·지연·실패 공개 |
| 기존 공개 사례와 누출 | 새 템플릿·정규화 원문·어휘 유사도 검사, AI 작성 한계 명시 |

## Source method

Ouroboros Path B 모호성 원장과 A(계약)·B(안전)·C(평가) AI 교차검증을 반영했다. 사용자는 다음 구현을 앞선 방식으로 위임했다. 사람의 실제 고객 정책 판단은 새로 확정하지 않는다.
