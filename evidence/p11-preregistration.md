# P11 결과 전 등록

- 범위: `SUPPORTED`이고 하위 action만 누락된 정확한 단일 구성요소의 기본 off 완전 재제안. 다른 상태·범주·인용·초안 실패는 별도다.
- 새 합성 개발셋: `fixtures/datasets_p11/dev.jsonl`, 6건, LF SHA-256 `5460813f06c5ab688699aee2fe53f5d412f9343cd19c35dc51a39454bdd3d407`; holdout 0건. `python scripts/build_p11_dataset.py`와 `python -c "from app.evaluate import validate_dataset; from pathlib import Path; print(validate_dataset(Path('fixtures/datasets_p11')))"`로 검산한다.
- 전체 과거 자료 314행과 ID·템플릿·원문 정확 일치 0. 문자 3-gram 최대 유사도 0.25 (`p11-dev-003` 대 `dev-006`). 정책 주제와 같은 코퍼스 공유, 독립 인간 gold 검토 부재는 남는다.
- 4건은 모두 `SUPPORTED`, 2건은 `SUPPORTED`+`UNSUPPORTED`이며 여섯 건 첫 질문의 top1을 `question_evidence`와 검산했다. 미지원 질문의 top1은 무관한 섹션일 수 있으며 인용 가능 gold는 빈 목록이다.
- 기준선과 후보를 동일 코드/모델 digest/코퍼스/장치/seed/온도/timeout/샌드박스에서 각 3회, 총 36제품 호출한다. 후보 플래그만 다르게 한다. P9/P10 개발 자료를 분모에 섞지 않는다.
- 개발 관문: 기준선 지원 하위 action 누락 ≥3, 후보 누락 ≥3 감소, 후보 검증 티켓 ≥9/12 및 순증 ≥3, 기준선 성공 손실 0; 정답 HOLD 6/6에서 `QUESTION_UNSUPPORTED` 사유 정확·POST/티켓 0; 무승인 POST/중복 티켓 0; 후보 timeout 0 및 p95 ≤30초와 기준선+5초. provenance/원시 감사 불일치 또는 노출 부족이면 판정 불가다. 실패하면 기본 off. 통과해도 기본 off이며 P12 새 holdout이 필요하다.
