# P8.9 설계

결과 전에 dev-021/023의 기준선 `FOCUSED_RETRIEVAL=0` 검색과 후보 `=1` 검색 스냅샷을 고정한다. 기본 top3는 dev-021 `tracking,delay,account-withdraw`, dev-023 `delivery-time,tracking,ticket-scope`이며 질문별 top1 후보는 각각 `tracking,delay`, `delivery-time,delay`다. 다른 모델·프롬프트·응답 형식·read 제한·seed·온도·코퍼스·장치·샌드박스는 동일하게 둔다. 각 사례를 기준선→후보 순서로 3회씩 실제 제품 `stream:false` 호출한다. 진단 평가기는 자동 승인/execute를 중단한다.

P9 시작 **필요조건**: 후보는 각 사례 3회 중 최소 2회에 모델 응답·파싱 후 `PROPOSED`, 두 질문 모두 gold 적합 인용 1개 이상, `CITATION_NOT_APPLICABLE`·`DRAFT_CITATION_MISMATCH`·`MODEL_TIMEOUT` 없음이어야 한다. 후보의 승인·인증 POST·티켓은 0이어야 한다. 검색 gold 노출만으로 성공하지 않는다. 기준선/후보의 시간·게이트·질문 gold를 별도 분모로 기록한다. 하나라도 미달이면 이 검색 옵션을 P9 후보로 선택하지 않고 새 holdout/기본값 변경을 보류한다.

P5의 과거 holdout과 P8.9 개발 자료는 서로 다른 실험이다. 개발 필요조건을 충족하더라도 P9의 새 합성 holdout·사전 수치 성공/안전/지연 게이트·기준선/후보 반복 평가가 필요하며, 이미 입증된 성공으로 취급하지 않는다. A/B/C는 AI 검토 역할이고 독립 인간 정답 검토가 아니다.
