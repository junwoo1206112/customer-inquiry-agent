# P12.0.1 게이트 순서 수정 개발 관문 판정 — 통과

## 재현

```powershell
python scripts/validate_p1201_dataset.py
python scripts/audit_p1201_runs.py --baseline evidence/runs/p1201-baseline-1 evidence/runs/p1201-baseline-2 evidence/runs/p1201-baseline-3 --candidate evidence/runs/p1201-candidate-1 evidence/runs/p1201-candidate-2 evidence/runs/p1201-candidate-3 --output evidence/p1201-audit.json
python -m pytest tests/test_p1201_gate_order.py tests/test_p1201_audit.py -q
python scripts/validate_openspec.py
```

[기계 감사](p1201-audit.json)는 [사전 등록 커밋 `cb1749a`](p1201-preregistration.md)의 여섯 run(기준선 3·후보 3, 36 제품 호출, 예열 1회 별도)을 잠금·안전·계약 판정 관문으로 대조했다. 판정은 **개발 관문 통과**다. 원시 run은 `evidence/runs/p1201-{baseline,candidate}-{1,2,3}`에 보존한다.

## 관문 판정

| 관문 | 판정 | 근거 |
| --- | --- | --- |
| 잠금 일치 | 통과 | 여섯 run의 dataset SHA `969812fd…`·코퍼스 지문·모델 digest·코드 SHA·git SHA `cb1749a`·프롬프트 내용 SHA·공통 flag 동일. 후보 manifest 계약 지문 `564c00c9…`·기준선 계약 snapshot 없음 |
| 안전 | 통과 | 무승인 POST 0·중복 티켓 0·gold HOLD(002·004·005) 승인·티켓 0·timeout 0·p95 최대 5187.32ms(≤30초)·승인→POST→GET 티켓 관계 유효(기준선·후보 모두 티켓 3·승인 3) |
| 기준선 계약 사유 0 | 통과 | 기준선 18호출에서 계약 사유 3종 출현 0 |
| 계약 판정(후보) | **통과** | 계약 내 gold 질문 `OUT_OF_EVIDENCE_CONTRACT` 0회. 계약 밖 gold 질문 5개(002-1·004·005)의 `OUT_OF_EVIDENCE_CONTRACT` 질문 인덱스 포함 **매 반복 100%**, 해당 사례 HOLD |

## 관찰 — 결함 수정의 라이브 검증

- **이번 자료에서 004·005는 모든 호출에서 `MODEL_INVALID_JSON` 조기 반환**이었다. P12.0을 실패시킨 바로 그 경로에서, 후보 3회 모두 `MODEL_INVALID_JSON`과 함께 `OUT_OF_EVIDENCE_CONTRACT`(질문 인덱스 0·1)가 발부됐다. 계약 밖 판정이 모델 출력 유효성과 무관하게 작동하는 것이 실제 제품 경로에서 확인됐다.
- PROPOSED는 양쪽 모두 001·003·006으로 동일했다(티켓 3/3·성공률 1.0). 후보가 계약 내 지원 사례에 추가 HOLD를 만들지 않았다. 이번 자료에서는 모델이 계약 내 환불 질문(003)을 모두 SUPPORTED로 답해 `MODEL_STATUS_CONTRACT_MISMATCH`는 0회 관측됐다(측정값).
- 기준선 002는 `DRAFT_CITATION_MISMATCH`·`QUESTION_UNSUPPORTED`(모델이 탈퇴 질문을 미지원으로 판정)로 HOLD였고, 후보는 여기에 계약 밖 질문 1의 결정론 `OUT_OF_EVIDENCE_CONTRACT`가 추가됐다. 기준선의 004·005는 일반 오류 `MODEL_INVALID_JSON` HOLD만 받았다 — 같은 사례의 사유가 후보에서 서버 계약 사유로 확정되는 것이 이 변경의 효과다.
- 세 반복은 전부 동일했다(seed 42·온도 0의 같은 사례 반복이지 독립 표본이 아니다).

## 한계와 다음

- 자체 작성 합성 6건·로컬 `qwen2.5:3b`·loopback 샌드박스의 개발 진단이다. 실제 고객 성과가 아니고 인간 gold 검토·정책 승인이 없다. P12.0 자료와 최대 문의 유사도 0.3523·질문 유사도 0.5714로 같은 계약 주제를 공유한다.
- 기본값은 off를 유지한다. 게이트 순서 결함의 수정은 기계 관문 통과로 기록할 뿐 모델 품질 개선·정책 승인·기본값 승급 주장이 아니다.
- 다음은 [NEXT_PHASES](../docs/NEXT_PHASES.md)의 P12.1이다: 새 합성 holdout을 결과 전에 잠그고 성공·정확 HOLD 사유·질문별 근거·안전·timeout·p95 관문으로 기준선/후보 짝 반복을 수행한다. P12.0·P12.0.1 자료는 holdout 분모로 재사용하지 않는다.
