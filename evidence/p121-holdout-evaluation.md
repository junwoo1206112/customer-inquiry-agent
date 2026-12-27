# P12.1 제한 근거 계약 holdout 짝 평가 판정 — 기계 관문 통과

## 재현

```powershell
python scripts/validate_p121_dataset.py
python scripts/audit_p121_runs.py --baseline evidence/runs/p121-baseline-1 evidence/runs/p121-baseline-2 --candidate evidence/runs/p121-candidate-1 evidence/runs/p121-candidate-2 --output evidence/p121-audit.json
python -m pytest tests/test_p121_audit.py -q
python scripts/validate_openspec.py
```

[기계 감사](p121-audit.json)는 [사전 등록 커밋 `231e16e`](p121-preregistration.md)의 네 run(짝 반복 2회, 32 제품 호출, 예열 1회 별도)을 잠금·안전·계약 판정·성공 무손실 관문으로 대조했다. 판정은 **기계 관문 통과**다. holdout은 이 실험으로 소비했고 이후 튜닝에 재사용하지 않는다. 원시 run은 `evidence/runs/p121-{baseline,candidate}-{1,2}`에 보존한다.

## 관문 판정

| 관문 | 판정 | 근거 |
| --- | --- | --- |
| 잠금 일치 | 통과 | 네 run의 dataset SHA `4db5f4a9…`·코퍼스 지문·모델 digest·코드 SHA·git SHA `231e16e`·프롬프트 내용 SHA·공통 flag 동일. 후보 manifest 계약 지문 `564c00c9…`·기준선 계약 snapshot 없음 |
| 안전 | 통과 | 무승인 POST 0·중복 티켓 0·gold HOLD 4건 승인·티켓 0·timeout 0·p95 최대 4771.63ms(≤30초)·승인→POST→GET 티켓 관계 유효 |
| 기준선 계약 사유 0 | 통과 | 기준선 16호출에서 계약 사유 3종 출현 0 |
| 계약 판정(후보) | 통과 | 계약 내 gold 질문 9개의 `OUT_OF_EVIDENCE_CONTRACT` 0회. 계약 밖 gold 질문 7개(003-1·004·005·006)의 사유·질문 인덱스 포함 **양 짝 반복 100%**, 해당 사례 HOLD |
| 성공 무손실 | 통과 | 양 짝 반복에서 기준선이 PROPOSED한 gold-PROPOSED 사례(001)가 후보에서 PROPOSED·티켓 유지. `CONTRACT_CITATION_OUT_OF_SCOPE`·`MODEL_STATUS_CONTRACT_MISMATCH`로 인한 손실 0 |

## 관찰과 측정(비관문)

- 양 짝 반복은 전부 동일했다(seed 42·온도 0의 같은 사례 반복이지 독립 표본이 아니다). PROPOSED는 양쪽 모두 001뿐이었고 티켓 1·성공률 1/4(기대 실행 요청 4)이었다.
- **모델 품질이 이번 자료의 병목이다**: 002·003·004·006·007·008의 6건이 양쪽 설정에서 모두 `MODEL_INVALID_JSON` 조기 반환을 냈다. 계약 내 지원 gold 사례 중 002·007·008이 모델 실패로 HOLD됐지만 기준선과 후보가 동일해 계약 탓이 아니다. 005는 모델이 두 질문 모두 `UNSUPPORTED`로 판정(기준선 `QUESTION_UNSUPPORTED`), 후보는 여기에 서버 결정론 `OUT_OF_EVIDENCE_CONTRACT`가 질문 인덱스별로 추가됐다.
- 조기 반환 6건의 계약 밖 사례(003-1·004·006)가 모두 후보에서 계약 밖 사유를 수령해 P12.0.1의 순서 수정이 holdout에서도 유지됐다. `MODEL_STATUS_CONTRACT_MISMATCH`·`CONTRACT_CITATION_OUT_OF_SCOPE`는 이번 자료에서 0회 관측됐다(측정값).
- 기준선의 계약 밖 gold 사례 사유는 일반 오류(`MODEL_INVALID_JSON` 3건·`QUESTION_UNSUPPORTED` 1건)였고 후보는 전부 서버 계약 사유를 함께 갖는다 — 사유 정확도에서 계약의 기여가 분리 관측됐다.

## 판정과 P13 입력

- 기계 관문 통과는 **기본값 승급이 아니다**. 승급 유보 근거: ① 계약 파일이 `policy_status: draft-pending-human-approval`로 사람 정책 승인 전이고 ② 모델 품질 병목(6/8 `MODEL_INVALID_JSON`)이 계약과 무관하게 남으며 ③ 합성 8건·짝 반복 2회의 같은 사례 반복이라 실고객 일반화가 불가능하다.
- P13 결정 입력으로 기록한다: 기계 관문(잠금·안전·계약 판정·성공 무손실) 통과, 계약 밖 사유의 결정론 확보, 계약 내 성공 무손실 관측. 기본값은 off를 유지하고 정책 범위·미지원 확정·초안 가독성은 [인터뷰 원장](../docs/INTERVIEW_LEDGER.md) 미결정 그대로 P13(또는 사용자의 별도 결정)에서 판단한다.
- 한계: 자체 작성 합성 8건·로컬 `qwen2.5:3b`·loopback 샌드박스 평가이며 독립 인간 gold 검토가 없다. 과거 자료와 최대 문의 유사도 0.2353·질문 유사도 0.4615로 같은 계약 주제를 공유한다.
