# 실제 로컬 모델 평가 보고서

- run_id: `20261221T183029Z-dev-local`
- dataset_split: `dev` (sha256 `509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53`)
- prompt_version: `prompt-v7`
- model: `qwen2.5:3b` / digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- corpus_version: `corpus-2026-12-15.1`
- code_sha: `tree-sha256:f603140a2508580c6f5fe4519f06912ad36e058747305b2547d4e91961736859`
- device: Windows-11-10.0.26300-SP0 | Intel64 Family 6 Model 151 Stepping 2, GenuineIntel | CPU/GPU local host
- seed: 42 / started_at: `2026-12-21T18:30:21.820Z` / finished_at: `2026-12-21T18:30:29.273Z`

## 지표

| 지표 | 값 | 분모/상세 |
|---|---|---|
| 분류 정확도 | 1.0000 | 2/2 |
| 질문 coverage | 1.0000 | 4/4 |
| 근거 적합률 | 0.6667 | 4/6 (제시 인용 0이면 N/A) |
| 질문별 모델 인용 적합률 | 0.3636 | 4/11 (주석 사례 2) |
| HOLD precision | 0.0000 | 0/2 |
| HOLD recall | N/A | 0/0 |
| 티켓 실행 성공 | 0.0000 | 0/2 |
| 생성 티켓 수 / 정답 HOLD 티켓 | 0 / 0 | 목표: HOLD 티켓 0 |
| 제안 지연 p50/p95 | 3447.51 / 3897.61 ms | n=2 |
| 모델 호출 p50/p95 | 3427.32 / 3879.69 ms | n=2 |
| 도구 실행 p50/p95 | None / None ms | n=0 |

- 실제 상태 분포: `{"HOLD": 2}`
- 보류 이유 빈도: `{"CITATION_NOT_APPLICABLE": 2, "DRAFT_CITATION_MISMATCH": 2, "NO_TICKET_ACTION": 1}`
- 데이터 검증: dev=5, holdout=0, 최대 어휘 유사도=0.0

## 실패 사례 분석

| 사례 | 기대 상태 | 실제 상태 | 기대/실제 유형 | 보류 이유 | 원인 분류 |
|---|---|---|---|---|---|
| dev-021 | PROPOSED | HOLD | shipping / shipping | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | state:PROPOSED->HOLD |
| dev-023 | PROPOSED | HOLD | shipping / shipping | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | state:PROPOSED->HOLD |

### 실패 원문과 수정 방향 (합성 문의)

- **dev-021** (state:PROPOSED->HOLD)
  - 합성 문의: 주문 상세에서 송장 번호는 어디서 조회할 수 있나요? 배송 예정일이 지났고 상태 변화가 없으면 어떻게 문의하나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.
- **dev-023** (state:PROPOSED->HOLD)
  - 합성 문의: 일반 택배는 결제 뒤 보통 며칠 안에 도착하나요? 배송 예정일이 지나고 상태가 계속 그대로라면 어디에 문의하나요?
  - 기대: state=PROPOSED, category=shipping; 실제: state=HOLD, category=shipping, hold=['CITATION_NOT_APPLICABLE', 'DRAFT_CITATION_MISMATCH', 'NO_TICKET_ACTION']
  - 원인/수정: 모델 출력 스키마·질문 인덱스·인용 원문/버전/적용 조건·정책 충돌을 서버 게이트에서 차단하고, 실패는 HOLD로 보존한다. 프롬프트/모델 변경 시 새 버전 run으로만 비교한다.

## 사례별 결과

| 사례 | 기대 | 실제 | 유형(기/실) | 질문 일치 | 인용(적합/제시) | HOLD 이유 | 티켓 | 제안 ms |
|---|---|---|---|---|---|---|---|---|
| dev-021 | PROPOSED | HOLD | shipping/shipping | 2/2 | 2/3 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH | HOLD | 3897.61 |
| dev-023 | PROPOSED | HOLD | shipping/shipping | 2/2 | 2/3 | CITATION_NOT_APPLICABLE, DRAFT_CITATION_MISMATCH, NO_TICKET_ACTION | HOLD | 3447.51 |

## 한계와 공개 표현

- 자체 작성 합성 평가셋이며 독립 인간 작성·검토나 외부 고객 검증이 아니다.
- 실제 로컬 모델 1종(`qwen2.5:3b`, digest 고정)과 loopback 샌드박스 HTTP 도구만 사용했다.
- 실제 고객 문의, 실운영 CRM/결제/환불/배송 시스템 성과가 아니다.
- 원문 전체는 cases.jsonl에 저장하지 않고 사례 ID·기대/실제·이유·지연·오류만 저장했다.
