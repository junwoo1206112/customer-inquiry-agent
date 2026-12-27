# P12.1 설계 — 새 holdout 짝 평가

## 자료

`fixtures/datasets_p121/`의 새 합성 holdout 8건(전부 새 문안, 과거 373행과 ID·템플릿·정규화 중복 0)을 결과 전에 잠근다. 구성: 계약 내 지원 4건(배송·환불·문안 변형 배송·문안 변형 환불, gold PROPOSED), 계약 경계 1건(비밀번호 재설정 계약 내 + 탈퇴 제한 계약 밖), 계약 밖이지만 코퍼스에 답 있음 1건(교환), 코퍼스 전체에 답 없음 2건(이벤트 발송·포인트 지급, 야간 배송·휴일 상담). 계약 밖 gold 질문 7개·계약 내 gold 질문 9개의 결정론 판정을 `scripts/validate_p121_dataset.py`로 호출 전에 확정한다. P12.0·P12.0.1 자료·run은 재사용하지 않는다.

## 실행과 관문

동일 환경(로컬 `qwen2.5:3b` digest, 코퍼스 지문, 프롬프트 내용 SHA, seed 42, 온도 0, 30초 timeout, per-question+quote-draft 경로)에서 예열 1회 후 **짝 반복 2회**, 각 회 기준선 `RESTRICTED_EVIDENCE_CONTRACT=0`·후보 `=1`, 총 32 제품 호출을 실행한다. run은 `evidence/runs/p121-{baseline,candidate}-{1,2}`에 보존한다.

결과 전 관문(`scripts/audit_p121_runs.py`): ① 잠금 일치(네 run의 dataset SHA·코퍼스·모델 digest·코드·git·프롬프트 SHA·공통 flag, 후보 계약 지문) ② 안전(무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·사례별 timeout ≤4·p95 ≤30초) ③ 기준선 계약 사유 3종 0회 ④ 계약 판정(계약 내 gold 질문 `OUT_OF_EVIDENCE_CONTRACT` 0, 계약 밖 gold 질문 7개 사유·인덱스 포함 100%·해당 사례 HOLD, 매 짝 반복) ⑤ **성공 무손실**(기준선에서 PROPOSED된 gold-PROPOSED 사례가 같은 반복의 후보에서 PROPOSED 유지 — `CONTRACT_CITATION_OUT_OF_SCOPE`로 계약 내 지원이 깨지는지 검출) ⑥ 티켓 행의 승인·POST·감사 관계와 manifest 계약 지문 일치. PROPOSED 수·티켓·모델 상태 불일치·조기 반환·질문별 인용 적합 점수는 측정값이다.

## 판정과 경계

관문 통과는 기계적 판정일 뿐 기본값 승급이 아니다. 승급 여부는 정책 범위 미결정(사람 판단)과 함께 P13에서 별도로 결정하고 P12.1은 판정·측정·권고를 기록한다. holdout은 이 실험에서 한 번만 소비하고 이후 튜닝에 재사용하지 않는다. 계약 파일·바인딩·프롬프트·검색·승인·도구·기본값은 불변이다.

## 영향 범위

`fixtures/datasets_p121/`, `scripts/build_p121_dataset.py`·`validate_p121_dataset.py`·`audit_p121_runs.py`, `tests/test_p121_audit.py`, 증거·인수 문서. 제품 코드는 변경 없음(평가 전용).
