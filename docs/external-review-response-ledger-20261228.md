# 외부 평가 대응 공개 원장 — 2026-12-28

이 원장은 여러 저장소에 걸친 평가 대응을 연결한다. 각 링크는 `review/external-evidence-20261228` 검토 브랜치의 고정 커밋을 가리킨다. 기본 브랜치 병합·배포·원격 CI 성공을 의미하지 않는다. A/B/C 검토는 AI 보조 관점 검토이며 실존 전문가 합의나 독립 인간 gold 검토가 아니다.

| 피드백과 대응 | 프로젝트·커밋 | 공개 증거와 검증 |
|---|---|---|
| 새 질문과 gold의 독립 검토 준비, 완결·안전 병기 | [고객 문의 Agent `24878a0`](https://github.com/junwoo1206112/customer-inquiry-agent/commit/24878a03e7a8eeb8ed4010e0bf32b43292334b83) | [p150 사전등록](../evidence/p150-preregistration.md), [검토 패킷](../evidence/independent-review-packet-20261228.md), [병기 표](../evidence/p150-completion-safety-view.md), `python scripts/validate_p150_dataset.py`, `python -m pytest -q` |
| 영어 원본 PDF 검색 실패 분류·단일 변수 후보 비교 | [Evidence-Gated Work Agent `fa64929`](https://github.com/junwoo1206112/Evidence-Gated-Work-Agent/commit/fa649299d2884c4ecd0c7e07424f091d1f32b8ff) | [검색 실패 분석](https://github.com/junwoo1206112/Evidence-Gated-Work-Agent/blob/fa649299d2884c4ecd0c7e07424f091d1f32b8ff/docs/retrieval-failure-analysis-2026-12-28.md), 후보는 기존 적중 2건 퇴행으로 승급 기각; `python scripts/evaluate_financebench_original_pdf.py --offline`, `python -m pytest -q` |
| 단일 seed의 1.0000 점수 범위 확장 | [Steel `0763fa0`](https://github.com/junwoo1206112/steel-surface-defect-classification/commit/0763fa08602f23dd6214d274fa3cf688a5061aec) | [사전등록](https://github.com/junwoo1206112/steel-surface-defect-classification/blob/0763fa08602f23dd6214d274fa3cf688a5061aec/02_%EA%B5%AC%ED%98%84/docs/preregistration-multiseed-2026-12-28.md), [경로 정보 제거 평가 수치](https://github.com/junwoo1206112/steel-surface-defect-classification/blob/0763fa08602f23dd6214d274fa3cf688a5061aec/02_%EA%B5%AC%ED%98%84/docs/evidence/multiseed-20261228.json), 가상환경 pytest 128개 통과. 기존 Git manifest 경로 접두사 재생성은 실험 문서에 공개 |
| 합성 제조 ML의 오경보·누락 공개 | [Manufacturing ML `6a9209c`](https://github.com/junwoo1206112/manufacturing-ml-portfolio/commit/6a9209c6d9f6dcd94c12bba7ef601af4ee9a9669) | [평가 조건과 SQL 재현 쿼리](https://github.com/junwoo1206112/manufacturing-ml-portfolio/blob/6a9209c6d9f6dcd94c12bba7ef601af4ee9a9669/docs/false_alarm_missed_disclosure_20261228.md), pytest 86개 통과 |
| DocumentOps 역할 범위 축소 | [DocumentOps `39c808f`](https://github.com/junwoo1206112/documentops-review-gateway/commit/39c808f48210e1d6b0653152bfc92906808c9b35) | README에서 텍스트 문서의 필드·금액 규칙 검증으로 서술; 코드·평가 기준선 변경 없음, pytest 전체 통과 |

## 미완료 경계

- p150 gold의 독립 인간 검토자는 아직 확보되지 않았다. 일반 로컬 모델·안정성 평가 함수는 p150 원본과 복사본을 차단한다. 검토 후 전용 실행 도구에서 완료 판정 내용을 확인해야 한다.
- P14.1의 수치는 이미 소비한 합성 holdout에만 해당한다. p150은 아직 모델 평가에 사용하지 않았다.
- Steel의 다중 seed·새 분할·입력 변형은 NEU-CLS 내부 평가이며 외부 데이터 일반화가 아니다.
- OpenSpec 저장소 구조 검사는 통과했지만 공식 OpenSpec CLI의 `--strict` 검증은 이 환경에서 실행하지 못했다.
