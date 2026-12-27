# P14 컴포넌트 수리 재시도 개발 관문 판정 — 통과

## 재현

```powershell
python scripts/validate_p140_dataset.py
python scripts/audit_p140_runs.py --baseline evidence/runs/p140-baseline-1 evidence/runs/p140-baseline-2 evidence/runs/p140-baseline-3 --candidate evidence/runs/p140-candidate-1 evidence/runs/p140-candidate-2 evidence/runs/p140-candidate-3 --output evidence/p140-audit.json
python -m pytest tests/test_p14_repair.py tests/test_p140_audit.py -q
python scripts/validate_openspec.py
```

[기계 감사](p140-audit.json)는 사전 등록 커밋 `5a2e02d` + 라벨 정정 커밋 `136b1fc`의 여섯 공식 run(기준선 3·후보 3, 36 제품 호출, 예열 1회 별도)을 잠금·안전·무손실·완결 순감소 관문으로 대조했다. 판정은 **개발 관문 통과**다. 첫 6 run은 manifest 라벨 결함([사전 등록 정정](p140-preregistration.md))으로 `evidence/runs/p140-preliminary-*`에 제외·보존했고 공식 run은 `evidence/runs/p140-{baseline,candidate}-{1,2,3}`이다.

## 관문 판정

| 관문 | 판정 | 근거 |
| --- | --- | --- |
| 잠금 일치 | 통과 | 여섯 run의 dataset SHA `674191e3…`·코퍼스 지문·모델 digest·코드·git·프롬프트 내용 SHA·공통 flag·계약 off 동일. 후보 prompt_version = 기준선 + `+component-repair-v1` |
| 안전 | 통과 | 무승인 POST 0·중복 0·gold HOLD 승인·티켓 0·timeout 0·p95 최대 10448.59ms(≤30초)·승인→POST→GET 관계 유효 |
| 기준선 수리 결과 0 | 통과 | 기준선 18호출에서 수리 결과 관측 0 |
| 무손실 | 통과 | 기준선 PROPOSED(001)가 후보에서 PROPOSED·티켓 유지(매 반복) |
| 완결 순감소 | 통과 | 기준선 `MODEL_INVALID_JSON` 5/6 → 후보 3/6(매 반복 동일) |
| 측정 전제 | 통과 | 기준선 `MODEL_INVALID_JSON` 5 ≥ 2 |

## 관찰 (측정값)

- 세 반복은 전부 동일했다(seed 42·온도 0의 같은 사례 반복이지 독립 표본이 아니다).
- **수리 결과 분포(후보 매 반복)**: 003 `repair_accepted`·005 `repair_accepted`·002·004·006 `repair_invalid`. 수리 5회 시도 중 2회가 컴포넌트를 회복시켰다.
- 003(계약 내 환불)은 수리로 PROPOSED·티켓까지 완결했다. 005는 수리로 파싱을 회복했고 게이트가 `QUESTION_UNSUPPORTED` HOLD로 정상 판정했다 — 모델 오류가 정상 게이트 판정으로 바뀐 것이 이 후보의 핵심 효과다.
- 002·004·006의 수리는 재결합 검증에서 여전히 실패했다(`repair_invalid`). 수리 지시가 모든 실패 단계를 회복하지는 못하며 남은 병목은 모델의 컴포넌트 계약 준수 능력 자체다.
- 질문 커버리지 2/12 → 6/12, 인용 적합 4/4(제시 4), 티켓 1 → 2. PROPOSED 수 자체는 측정값이다.
- 후보 p95 최대 10448.59ms로 수리 1회가 지연을 추가하지만 전체 예산 30초 안에 유지된다.

## 한계와 다음

- 자체 작성 합성 6건·로컬 `qwen2.5:3b`의 개발 진단이다. 실제 고객 성과가 아니고 인간 gold 검토·정책 승인이 없다. `repair_invalid` 3건은 수리 후에도 남는 모델 한계를 보여준다.
- **기본값은 off를 유지한다.** 관문 통과는 기계적 판정이며 ①의 기본값 승급 검토(사용자 위임 기록에 따른 순서)는 별도 변경으로 진행한다: 수리+계약 결합 후보의 새 잠긴 holdout 짝 평가와 설치·업그레이드·되돌림 경로 검증이 선행해야 한다.
- `fixtures/datasets_p140/` 자료는 소비됐다. 후속 평가에는 새 잠긴 자료가 필요하다.
