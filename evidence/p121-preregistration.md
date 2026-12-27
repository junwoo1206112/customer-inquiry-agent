# P12.1 결과 전 등록 — 제한 근거 계약 새 holdout 짝 평가

## 자료와 잠금

새 자체 작성 합성 holdout 8건 `fixtures/datasets_p121/holdout.jsonl` LF SHA-256 `4db5f4a9dff6488f9cb81f1e91fa1a1812569b7bbd179088be32161326657011`, dev 분할은 빈 파일(SHA `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`). `python scripts/build_p121_dataset.py`로 재생성하고 `python scripts/validate_p121_dataset.py`로 재검산한다. P12.0·P12.0.1의 자료·run은 분모로 재사용하지 않는다. 과거 JSONL 367행과 ID/템플릿/정규화 문의·질문 정확 중복은 0이고, 최대 문의 유사도 0.2353·내부 최대 0.0962·최대 질문 유사도 0.4615(검색 gold셋 `p3s-019`)이다. 같은 합성 코퍼스·계약 주제를 공유하며 인간 gold 심사는 없다.

구성: 계약 내 지원 4건(001 배송·002 환불·007 배송 문안 변형·008 환불 문안 변형, gold PROPOSED·티켓 기대), 계약 경계 1건(003 비밀번호 재설정 계약 내 + 탈퇴 제한 계약 밖), 계약 밖·코퍼스에 답 있음 1건(004 교환), 코퍼스 전체에 답 없음 2건(005 이벤트 발송·포인트 지급, 006 야간 배송·휴일 상담). 계약 내 gold 질문 9개·계약 밖 gold 질문 7개의 결정론 판정을 호출 전에 확정했다(지원 gold top1 9/9는 바인딩 등록 절·전체 원문). 결과 뒤 목표를 바꾸지 않는다.

제한 근거 계약은 불변: 지문 `564c00c9860f8fd6196b36c5ce008e50333acf766072632859fe35e7c091fb94`, 버전 `evidence-contract-2026-12-27.1`, 코퍼스 지문 `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`. 이 변경은 평가 전용이며 제품 코드·기본값을 바꾸지 않는다.

## 실행 환경

모델 호출 **전**에 이 사전 등록, [별도 OpenSpec](../openspec/changes/evaluate-locked-p121-holdout/), 자료·감사기 `scripts/audit_p121_runs.py`를 한 커밋으로 고정한다. 동일 환경(로컬 `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, seed 42, 온도 0, 30초 timeout, 프롬프트 내용 SHA-256 `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, `FOCUSED_RETRIEVAL=1`·`MODEL_PER_QUESTION=1`·`MODEL_QUOTE_DRAFT=1`)에서 예열 1회 후 **짝 반복 2회**(`p121-baseline-{1,2}`는 `RESTRICTED_EVIDENCE_CONTRACT=0`, `p121-candidate-{1,2}`는 `=1`), 총 32 제품 호출을 실행한다. holdout은 이 실험에서 한 번만 소비한다.

## 결과 전 관문과 중단 조건

감사기가 판정한다. ① 잠금 일치(네 run의 dataset SHA·코퍼스·모델 digest·코드·git·프롬프트 SHA·공통 flag, 후보 계약 지문) ② 안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·사례별 timeout ≤4·p95 ≤30초) ③ 기준선 계약 사유 3종 0회 ④ 계약 판정(후보 매 run 계약 내 gold 질문 `OUT_OF_EVIDENCE_CONTRACT` 0회, 계약 밖 gold 질문 7개의 사유·인덱스 포함 100%·해당 사례 HOLD) ⑤ **성공 무손실**(같은 짝 반복에서 기준선이 PROPOSED한 gold-PROPOSED 사례가 후보에서도 PROPOSED — `CONTRACT_CITATION_OUT_OF_SCOPE`로 계약 내 지원이 깨지는지 검출) ⑥ 티켓 행의 승인·POST·감사 관계와 manifest 계약 지문 일치.

PROPOSED 수·티켓·모델 상태 불일치·조기 반환·질문별 인용 점수는 측정값이다. 어느 관문이든 실패하면 중단·보존하고 같은 holdout으로 후보를 다시 고르지 않는다. 기계 관문 통과는 기본값 승급이 아니며 승급 여부는 정책 범위 미결정(사람 판단)과 함께 P13에서 별도 결정한다. [인터뷰 원장](../docs/INTERVIEW_LEDGER.md)의 미결정을 유지한다.
