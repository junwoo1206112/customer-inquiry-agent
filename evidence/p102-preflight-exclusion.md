# P10.2 예비 run 제외 기록

사전 등록 커밋 `8844a91c05093372c20a08d34af175e6f1d8da7d`에서 새 합성 개발 7건을 세 번 실행했으나, 원시 감사가 각 manifest의 `diagnostic_only=false`를 거부했다. [평가기](../app/evaluate.py)는 자료 manifest의 `purpose`가 `development diagnosis only; no promotion holdout`와 정확히 같을 때 개발 진단으로 표기한다. 첫 자료 manifest는 `controlled development diagnosis only; no promotion holdout`여서 표시가 달랐다. 결과의 분류·성공·지연 수치는 공식 P10.2 판정에 사용하지 않는다.

질문·gold·`dev.jsonl` LF SHA `c3295d13a78e2bb25fcae8356a13913a6b8810c2587e931cf20a505df7b34c4a`, 모델 및 제품 코드는 바꾸지 않고 자료 manifest의 `purpose`만 교정했다. 예비 원시는 `evidence/runs/p102-preflight-excluded-{1,2,3}`으로 보존했다. 공식 7건×3회는 교정 커밋 뒤 새 run 경로에서 다시 실행하며, 이 예비 21호출을 분모에 합치지 않는다. 이 오류가 모델 응답 자체를 바꾸었다는 증거는 없지만, 잘못된 provenance 표시를 수용하지 않기 위한 제외다.
