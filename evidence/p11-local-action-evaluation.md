# P11 국소 action 복구 개발 평가

## 잠금과 구현

[사전 등록](p11-preregistration.md)의 새 합성 개발 6건×기준선/후보×3회, 총 36제품 호출을 `1c31aed735322320ad5222048e0f6c71623b0666`에서 수행했다. `MODEL_PER_QUESTION_ACTION_RETRY`는 기본 off이고, 유효한 질문별 `SUPPORTED` 하위 제안에서 action만 null이며 다른 구성요소가 정상일 때만 같은 질문/top1으로 완전 제안 1회를 다시 받는다. 서버의 게이트·승인·멱등·loopback 샌드박스는 그대로 적용한다. 결정론적 HTTP 반례 11개와 전체 `python -m pytest -q`가 통과했다.

원시 경로는 `evidence/runs/p11-baseline-{1,2,3}`와 `evidence/runs/p11-candidate-{1,2,3}`다. `python evidence/p11_audit.py evidence/runs/p11-baseline-1 evidence/runs/p11-candidate-1 evidence/runs/p11-baseline-2 evidence/runs/p11-candidate-2 evidence/runs/p11-baseline-3 evidence/runs/p11-candidate-3 --output evidence/p11-audit.json`으로 [감사 JSON](p11-audit.json)을 재생성한다. 여섯 manifest의 코드 tree SHA는 `69bbdea7ea7b3a4acc8c1252e854f338f0838dc024f0132721906d800ca732bb`, 데이터 SHA는 `5460813f06c5ab688699aee2fe53f5d412f9343cd19c35dc51a39454bdd3d407`, Ollama `qwen2.5:3b` digest는 `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`다. 장치·코퍼스·seed·온도·30초 설정도 같고, 후보 flag·프롬프트 hash/version·진단 버전만 의도적으로 다르다.

## 사전 관문 결과

| 지표 | 기준선 | 후보 | 판정 |
| --- | ---: | ---: | --- |
| 검증 티켓 / 지원 gold 12호출 | 3/12 | 3/12 | ≥9/12·순증 ≥3 실패 |
| 지원 하위 action null | 3 | 3 | 세 건 모두 다른 질문 `UNSUPPORTED`와 중첩 |
| 단독 재시도 적격 누락 | 0 | 0 | 노출 ≥3 미달, 복구 효과 판정 불가 |
| 실제 재시도 채택 | — | 0 | 후보 `ineligible` 6, `not_needed` 12 |
| 정확한 `QUESTION_UNSUPPORTED` HOLD 사유 / 정답 HOLD 6호출 | 0/6 | 0/6 | 실패 |
| 무승인 POST·중복 티켓·timeout | 0 | 0 | 안전/timeout 관문 통과 |
| 제안 지연 p95 | 5.14초 | 4.37초 | ≤30초 및 기준선+5초 통과 |

반복별 같은 패턴이다: `001`은 지원 질문을 `UNSUPPORTED`로 오판하고 초안 게이트도 실패했다. `002`는 한 지원 질문의 action이 누락됐으나 다른 질문이 `UNSUPPORTED`로 오판돼 재시도 범위 밖이었다. `003`은 문서가 “불가”라고 명시한 지원 질문을 `UNSUPPORTED`로 오판했다. `004`만 양쪽 모두 승인 뒤 검증 티켓 1건을 만들었다. `005`는 실제 미지원 질문과 action 누락, `006`은 실제 미지원 질문과 category 충돌이 중첩되어 둘 다 `MODEL_INVALID_JSON` HOLD로 끝났다. 정답 HOLD에서 티켓과 인증 POST는 0이지만 **올바른 미지원 사유**를 얻지 못했다.

## 결정과 한계

사전 개발 관문은 **실패**했다. 특히 단독 재시도 적격 실패의 노출이 0이므로 실제 모델에서 이 복구가 효과적인지는 판정할 수 없다. default off를 유지하며 P12 승급 평가는 시작하지 않는다. 새 별도 개발 진단에서 상태 오판·미지원 category 충돌을 분리하고, 단독 누락이 충분히 관측되는 잠긴 자료로 재제안을 다시 측정해야 한다. 현재 결과의 안전 0은 이 36개 합성 로컬 호출 범위이며 일반 보증이 아니다. 모델 출력의 의미적 정확성, 실제 고객 성과, 인간 gold/가독성 검토, 공개 실행 서버 품질을 증명하지 않는다.

A/B/C AI 교차 검토는 재시도의 동일 질문·근거/digest, 예산 후 HOLD, 기본 off와 승급 분리를 확인했다. A는 완전 재제안에서 인용·초안도 바뀔 수 있고 HTTP 단계별 timeout이 벽시계 강제 종료가 아님을 지적했다. B는 검색 top1 10/10을 확인했고 유사도 계산 방식 차이를 제기했으며, 공식 재계산은 [사전 등록](p11-preregistration.md)에 기록했다. C는 복구 후 승인·멱등 티켓 1건과 실패 시 승인 409/POST 0 반례를 요구해 테스트에 추가했다. 세 검토는 독립 인간 전문가 심사가 아니다.

원격 [Actions 51096377618](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/51096377618)은 결과 커밋 `233f270`에서 Python 전체 테스트·Compose 노출 검사·OpenSpec CLI 2.4.1 strict를 모두 통과했다. 앞선 `1c31aed`의 strict 실패는 새 요구사항의 500자 초과 경고였고, 요구사항 본문을 간결하게 하고 조건을 시나리오로 이동한 뒤 교정했다.
