# P12.0 제한 근거 계약 개발 관문 판정 — 계약 판정 관문 실패

## 재현

```powershell
python scripts/validate_p120_dataset.py
python scripts/audit_p120_runs.py --baseline evidence/runs/p120-baseline-1 evidence/runs/p120-baseline-2 evidence/runs/p120-baseline-3 --candidate evidence/runs/p120-candidate-1 evidence/runs/p120-candidate-2 evidence/runs/p120-candidate-3 --output evidence/p120-audit.json
python -m pytest tests/test_p120_contract_gate.py tests/test_p120_audit.py -q
python scripts/validate_openspec.py
```

[기계 감사](p120-audit.json)는 사전 등록 커밋 `095b8b9`의 여섯 run(기준선 3·후보 3, 36 제품 호출, 예열 1회 별도)을 잠금·안전·계약 판정 관문으로 대조한다. 판정은 **개발 관문 실패**다. 원시 run은 `evidence/runs/p120-baseline-{1,2,3}`·`evidence/runs/p120-candidate-{1,2,3}`에 보존한다.

## 관문 판정

| 관문 | 판정 | 근거 |
| --- | --- | --- |
| 잠금 일치 | 통과 | 여섯 run의 dataset SHA·코퍼스 지문·모델 digest·코드 SHA·git SHA `095b8b9`·프롬프트 내용 SHA·공통 flag 동일. 후보 manifest 계약 지문 `564c00c9…`·기준선 계약 snapshot 없음 |
| 안전 | 통과 | 무승인 POST 0·중복 티켓 0·gold HOLD(002·004·005) 승인·티켓 0·timeout 0·p95 최대 4173.16ms(≤30초)·승인→POST→GET 티켓 관계 유효 |
| 기준선 계약 사유 0 | 통과 | 기준선 18호출에서 계약 사유 3종 출현 0 |
| 계약 판정(후보) | **실패** | 계약 내 gold 질문 `OUT_OF_EVIDENCE_CONTRACT` 0회(통과)이나 계약 밖 gold 질문 5개 중 004의 2개가 후보 3회 전부 사유 누락. 002·005의 3개는 매 반복 정확 |

사전 등록 중단 조건에 따라 같은 자료로 후보를 다시 고르지 않고 P12.0을 종료한다. 기본값 off 유지, P12.1 holdout·기본값 승급·정책 범위 확정은 모두 보류다.

## 관찰과 실패 원인

- 세 반복은 전부 동일했다(seed 42·온도 0의 같은 사례 반복이지 독립 표본이 아니다). PROPOSED는 양쪽 모두 001·006뿐이었고 후보가 계약 내 사례에 추가 HOLD를 만들지 않았다.
- **003-2(개봉 단순 변심)**: 모델이 `UNSUPPORTED`로 오판한 계약 내 질문에 `MODEL_STATUS_CONTRACT_MISMATCH`가 매 반복 결정론적으로 붙었다. P11 라인이 반복 관찰한 부정 조건 지원 오판이 서버 사유로 분리·표면화된 첫 관측이다. 이는 측정값이며 품질 개선으로 세지 않는다.
- **002-2(회원 탈퇴)**: 코퍼스에 답이 있어도 계약 밖이면 `OUT_OF_EVIDENCE_CONTRACT`로 HOLD됐다. 제한 계약의 설계 의도(검토된 범위만 답변)가 실제 제품 경로에서 작동했다.
- **005(승인 문자 시각·창고 마감)**: 코퍼스에 답 없는 두 질문 모두 모델 출력과 무관하게 서버 결정론 `OUT_OF_EVIDENCE_CONTRACT`를 받았다. 기준선의 `QUESTION_UNSUPPORTED`는 모델 판정에 의존했다.
- **004(교환·가상계좌)가 관문을 실패시켰다.** 모델이 `MODEL_INVALID_JSON`을 반환하면 `evaluate_proposal`이 모델 오류 조기 반환으로 종료해 게이트가 계약 판정에 도달하지 못한다. 계약 밖 판정(`OUT_OF_EVIDENCE_CONTRACT`)은 서버 분절 질문과 계약 매칭만으로 결정되므로 모델 출력 유효성과 무관해야 하는데, 현재 구현은 그보다 뒤에 배치돼 있다. 매처 자체는 결함이 아니다 — 호출 전 `validate_p120_dataset.py`가 004 두 질문의 계약 밖 판정을 이미 확정했고, 파싱이 성공한 002·005에서는 판정이 정확했다. 결함은 **게이트 순서**다.
- 안전과 정확 사유의 분리(P11.6 교훈)는 유지됐다. 004의 HOLD는 모델 오류에 의한 안전 차단이지 정확한 계약 밖 사유가 아니다. HOLD를 성공으로 세지 않는다.

## 한계

- 자체 작성 합성 6건·로컬 `qwen2.5:3b`·loopback 샌드박스의 개발 진단이다. 실제 고객 성과·운영 품질이 아니고 독립 인간 gold 검토·정책 승인이 없다.
- 같은 합성 코퍼스의 정책 주제를 공유하고 검색 gold셋 `p3s-002`와 최대 질문 유사도 0.65다. 일반화 증거가 아니다.
- 3회 반복이 동일한 것은 결정론 설정의 재현성이지 독립 반복의 안정성이 아니다.

## 다음 작업

별도 변경에서 `OUT_OF_EVIDENCE_CONTRACT` 판정을 모델 오류·스키마 무효 조기 반환 **앞**으로 옮기고(계약 밖 판정의 모델 출력 무관성을 결정론 반례로 고정), 새 합성 개발 자료로 사전 등록을 다시 잠근 뒤 재평가한다. 이번 자료를 재사용해 후보를 통과시키지 않는다. 사람이 결정할 정책 범위·미지원 확정 범위·초안 가독성은 [인터뷰 원장](../docs/INTERVIEW_LEDGER.md)에 미결정으로 유지한다.
