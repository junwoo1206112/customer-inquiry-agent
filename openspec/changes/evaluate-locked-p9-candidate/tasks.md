# P9 작업

- [x] 후보 한 구성·새 합성 holdout LF SHA·수치 관문을 실제 모델 결과 전에 고정한다.
- [x] 이전 자료와 중복 위험·질문 gold·코퍼스 적용성을 검산한다. (이전 293행과 ID/template/정규화 원문 동일 0, 최대 문자 3-gram 유사도 0.230, 지원 질문 top1 gold 6/6; 같은 정책 주제의 의미 중복 위험은 남음)
- [x] 동일 커밋·모델/코퍼스/호스트의 기준선→후보 2쌍을 실제 제품·샌드박스로 실행한다. ([원시·감사](../../../evidence/p9-locked-holdout-evaluation.md): 각 반복 0/3→2/3 검증 티켓)
- [x] 원시 감사·A/B/C 한계·기본값 판정·README/HANDOFF·원격 CI를 기록한다. ([평가](../../../evidence/p9-locked-holdout-evaluation.md), [Python·Compose·OpenSpec strict CI 성공](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50921052490), 기본 off)
