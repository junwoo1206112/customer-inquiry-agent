# Design — 읽기 전용 원시 run 진단

네 보존 run의 동일 case ID를 짝으로 읽는다. `hold_reason_codes`, `model_attempts[0].composition_diagnostic`의 `stage`, `question_index`, `component_facts`, `retry_outcome`만 관측 사실로 사용한다. 검색 결과와 gold는 맥락으로만 기록한다. 단계 코드만으로 모델 내부의 근본 원인이나 수리 후 응답의 정확한 바이트를 단정하지 않는다.

두 반복이 일치하는지 검산하고 사례 수(3/8)와 반복 관측 수(6회)를 섞지 않는다. 생성한 문서는 기존 P14.1 판정의 보충 자료이며 품질 개선이나 새 평가로 계산하지 않는다.
