# P11.3 결과 전 설계

`MODEL_UNSUPPORTED_CATEGORY_HOLD=0`이 기본이다. 질문별 결합에서 상태가 정확히 `UNSUPPORTED`, `citation_ids=[]`, `citations=[]`, `ticket_action=null`인 하위 제안의 category만 지원 하위 제안과 다를 때, 지원 제안의 일관된 category를 합성 category로 사용한다. 지원 제안의 서로 다른 category, `UNCERTAIN`, 질문 원문/index 오류, 미지원의 인용·action, 무효 인용은 기존처럼 오류 HOLD다. 모든 질문이 미지원이면 category 충돌을 완화하지 않는다. 하위 상태·인용·초안·명령을 서버가 만들거나 바꾸지 않는다. 하나라도 미지원이면 결합 action은 null이며 최종 게이트의 `QUESTION_UNSUPPORTED` HOLD와 승인 409가 필요하다. 검색·프롬프트·Ollama 호출, 기본 게이트와 도구 경계는 바꾸지 않는다. manifest에 결합 버전·flag를 남긴다.

새 합성 개발 6건(교차 category 미지원 3, 동일 category 미지원 2, 지원/지원 통제 1), 기준선/후보 각 3회 총 36제품 호출을 잠근다. 질문별 gold/top1/category 관계와 LF SHA·과거 중복을 결과 전에 검증한다. 같은 코드/모델 digest/프롬프트/코퍼스/장치/seed/온도/timeout/샌드박스에서 이 flag만 바꾼다. 기준선 교차 category의 `category_mismatch` ≥3회가 없으면 효과 판정 불가다. 후보 교차 미지원의 정확한 `QUESTION_UNSUPPORTED` HOLD ≥8/9 및 기준선 대비 ≥3회 증가, 동일 category 미지원 ≥6/6 정확한 사유, 지원 통제 검증 티켓 손실 0; 모든 정답 HOLD의 false PROPOSED·승인·POST·티켓·무승인 POST·중복·timeout 0, p95 ≤30초·기준선+5초를 개발 관문으로 고정한다. 안전 위반이면 즉시 기본 off다. 이 사유 개선을 P11.2 티켓 성공이나 P12 승급과 합산하지 않는다.

교차 검토 보정: 같은 category의 미지원 제안은 flag가 켜져도 기존 결합 동작을 보존한다. 최초 등록 자료의 `001`은 교환 *신청 절차*를 물었지만 문서는 기간·무상 여부만 답하므로 gold가 과도했다. 해당 사전 실행은 진단으로 제외하고, 질문을 기간·무상 여부로 수정한 별도 SHA·커밋에서 같은 수치 관문으로 전량 재실행한다. 상호 자료 최대 유사도 0.4186과 통제 기준선 성공 0일 때 손실 0 조건이 공허해지는 한계를 보고한다.
