# Tasks: bounded full reproposal

- [x] Q2 범위·A/B/C 결정과 평가 기준을 코드보다 먼저 원장·원본 spec/design/tasks·이 변경에 기록하고 OpenSpec strict를 확인한다. (`python scripts/validate_openspec.py`, 3개 변경 valid)
- [x] 새 40건 합성 holdout을 작성·주석·잠그고 이전 공개 dev/holdout과 ID·템플릿·원문·유사도 검사를 완료한다. (`python scripts/validate_q2_dataset.py`, `evidence/q2-reproposal-evaluation.md`)
- [x] off 기본값과 최대 1회·15초 전체 재제안, 전체 재게이트, 호출별 감사·manifest 출처를 구현한다. (`tests/test_proposal_retry.py`, `tests/test_model_adapter.py`)
- [x] 재제안 정상·다른 첫 실패·두 번째 오류/타임아웃·잘못된 근거·HOLD 승인 차단·POST 0의 계약 테스트를 추가한다. (`python -m pytest -q`)
- [x] 기존 dev에서 후보를 검증하고 후보 코드·프롬프트를 고정한다. 새 holdout은 후보 선택에 사용하지 않는다. (`evidence/runs/q2-candidate-dev/`, 후보 재제안 4·추가 성공 0)
- [x] 새 holdout baseline/off와 후보/on을 각 1회 실행해 사례별 짝 비교·지연·안전 지표를 보고하고 사전 승급 기준으로 기본값을 결정한다. (`evidence/q2-paired-comparison.json`, 성공 6→6·기본 off)
- [x] 전체 pytest·Ruff·계약 평가·OpenSpec strict와 해당 커밋의 원격 CI를 확인하고 README·HANDOFF·원장·evidence를 갱신한다. (`evidence/q2-reproposal-evaluation.md`; 커밋 `7aacfa9`의 Actions run `50512352576` 성공)

완료 기준: 재제안 안전 경계와 출처·새 잠긴 평가의 결과가 재현 가능하게 기록됨. 승급 실패 시 실험 결과는 보존하되 기본값 off를 유지한다.
