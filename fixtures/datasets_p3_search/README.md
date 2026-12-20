# P3 합성 질문별 검색 평가

`questions.jsonl`의 질문별 정답 섹션은 검색 top 3 결과를 조건으로 넣지 않고 작성했다. 이후 현재 검색 결과의 모든 top 3 후보에 질문별 적합/부적합 주석을 채웠다. SHA-256과 코퍼스 지문은 `manifest.json`에 잠겨 있다. AI가 작성한 합성 주석이며 독립 인간 검토는 없다.

`python scripts/evaluate_p3_search.py --output fixtures/datasets_p3_search/baseline-evidence.json`으로 사례별 검색 결과와 지표를 재현한다. `recall_at_3`의 분모는 답변 가능한 질문만 포함한다. `retrieval_candidate_appropriateness`는 top 3 검색 후보 중 적용 가능한 정답 섹션의 비율이다. **모델이 선택한 인용은 평가하지 않았다.** 미지원·상충 질문은 recall 분모에서 제외하고 별도로 센다.

현재 25문항 중 답변 가능 22, 미지원 2, 상충 1이다. 현재 검색기 결과는 recall@3 22/22, 후보 적합성 22/75다. 질문 문구가 코퍼스와 비슷한 단일 작성자 합성 데이터이므로 높은 recall을 외부 일반화 성능으로 해석하지 않는다.
