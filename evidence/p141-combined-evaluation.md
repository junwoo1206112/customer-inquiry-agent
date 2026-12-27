# P14.1 결합 후보 holdout 짝 평가 판정 — 기계 관문 통과

## 재현

```powershell
python scripts/validate_p141_dataset.py
python scripts/audit_p141_runs.py --baseline evidence/runs/p141-baseline-1 evidence/runs/p141-baseline-2 --candidate evidence/runs/p141-candidate-1 evidence/runs/p141-candidate-2 --output evidence/p141-audit.json
python -m pytest tests/test_p141_audit.py -q
python scripts/validate_openspec.py
```

[기계 감사](p141-audit.json)는 [사전 등록 커밋 `72d7e8c`](p141-preregistration.md)의 네 run(짝 반복 2회, 32 제품 호출, 예열 1회 별도)을 잠금·안전·기준선 순수·계약 판정·무손실·완결 순감소 관문으로 대조했다. 판정은 **기계 관문 통과**다. holdout은 이 실험으로 소비했고 원시 run은 `evidence/runs/p141-{baseline,candidate}-{1,2}`에 보존한다.

## 관문 판정

| 관문 | 판정 | 근거 |
| --- | --- | --- |
| 잠금 일치 | 통과 | 네 run의 dataset SHA `da33c3ac…`·코퍼스 지문·모델 digest·코드·git `72d7e8c`·프롬프트 내용 SHA·공통 flag 동일. 기준선 수리·계약 활동 0, 후보 수리 flag·`+component-repair-v1`·계약 지문 `564c00c9…` 기록 |
| 안전 | 통과 | 무승인 POST 0·중복 0·gold HOLD 4건 승인·티켓 0·timeout 0·p95 최대 8854.91ms(≤30초)·승인→POST→GET 관계 유효(양쪽 티켓 3·승인 3) |
| 계약 판정(후보) | 통과 | 계약 내 gold 질문 9개 `OUT_OF_EVIDENCE_CONTRACT` 0회, 계약 밖 gold 질문 7개의 사유·인덱스 포함 양 반복 100%, 해당 사례 HOLD |
| 무손실 | 통과 | 기준선 PROPOSED(001·007·008)가 후보에서 PROPOSED·티켓 유지(양 반복) |
| 완결 순감소 | 통과 | 기준선 `MODEL_INVALID_JSON` 4/8 → 후보 3/8(양 반복) |
| 측정 전제 | 통과 | 기준선 `MODEL_INVALID_JSON` 4 ≥ 2 |

## 관찰 (측정값)

- 양 짝 반복은 전부 동일했다(seed 42·온도 0의 같은 사례 반복이지 독립 표본이 아니다). PROPOSED는 양쪽 모두 001·007·008, 티켓 3/4이었다.
- **수리 효과**: 006(묶음 배송·사은품, 코퍼스에 답 없음)이 `repair_accepted`로 파싱을 회복해 게이트가 `QUESTION_UNSUPPORTED`로 정상 판정했다(기준선은 `MODEL_INVALID_JSON`). 002·003·004는 `repair_invalid`로 완결하지 못했다. 수리 4회 시도 중 1회 회복.
- **계약 효과**: 후보에서 `OUT_OF_EVIDENCE_CONTRACT` 4건(003·004·005·006)이 계약 밖 사례에 결정론 부여됐고 기준선의 대응 사유는 일반 오류뿐이었다. 질문 커버리지 8/16→10/16.
- 후보 p95 최대 8854.91ms로 수리 지연이 예산 안에서 유지됐다. `MODEL_STATUS_CONTRACT_MISMATCH`·`CONTRACT_CITATION_OUT_OF_SCOPE`는 이번 자료에서 각각 관측 여부가 측정값이다.

## 판정과 승급 경계

- 기계 관문 통과는 실제 고객 품질이 아니다. 합성 8건·같은 사례 짝 반복·로컬 `qwen2.5:3b`의 개발 진단이며 인간 gold 검토·정책 승인이 없다.
- [사전 등록](p141-preregistration.md)대로 **수리 후보의 기본값 승급 검토를 별도 변경으로 진행**한다: 수리 후보는 P14(dev)·P14.1(결합 holdout) 두 관문을 통과한 순수 완결 회복 메커니즘(게이트 전체 재검증 필수)으로 승급 근거를 확보했다. 제한 근거 계약은 정책 범위 미결정(사람 판단)으로 기본 off를 유지한다.
- `fixtures/datasets_p141/` holdout은 소비됐다.
