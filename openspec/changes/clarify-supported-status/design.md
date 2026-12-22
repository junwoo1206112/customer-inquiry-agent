# P11.2 결과 전 설계

`MODEL_SUPPORTED_STATUS_GUIDANCE=0`이 기본이다. `MODEL_PER_QUESTION=1`일 때만 기존 SYSTEM_PROMPT 뒤에 한 문단을 추가한다: 문서가 질문에 직접 답한다면 답이 가능·불가·제한·절차·기간 중 무엇이든 `SUPPORTED`; 실제로 답이 없을 때만 `UNSUPPORTED`; 문서 상충은 `UNCERTAIN`. 검색 단어가 겹치거나 모델이 지원이라 주장하는 것만으로 지원으로 확정하지 않는다. category, action, 결합, 검색, 서버 게이트·승인·도구 코드는 바꾸지 않는다. 프롬프트 버전·내용 SHA와 후보 flag를 manifest에 남긴다.

새 합성 개발 5건(지원/지원 3, 지원/실제 미지원 2), 각 기준선/후보 3회, 총 30제품 호출을 잠근다. 지원 질문 top1 gold, 미지원 전체 코퍼스 답 부재, ID·템플릿·문안/LF SHA·과거 중복을 결과 전에 검증한다. 같은 코드/모델 digest/코퍼스/장치/seed/온도/timeout/샌드박스에서 이 flag만 바꾼다. 기준선 지원→미지원 오판 ≥3회 노출이 없으면 개선 효과 판정 불가다. 후보의 지원 질문 상태 ≥8/9, 검증 티켓 ≥6/9 및 순증 ≥3, 기준선 성공 손실 0, 정답 HOLD 6/6 정확한 `QUESTION_UNSUPPORTED` 사유와 승인·POST·티켓 0, false PROPOSED/무승인 POST/중복/timeout 0, p95 ≤30초 및 기준선+5초를 개발 관문으로 고정한다. 한 안전 위반이면 중단·기본 off다. 통과해도 P12 새 holdout 승급은 별도다.
