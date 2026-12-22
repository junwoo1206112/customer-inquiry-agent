# P10.1 사전 설계

## 질문·자료 잠금

인터뷰 질문은 (1) 지원 하위 제안에 `ticket_action: null`이 생기는가, 아니면 action category가 제안 category와 다른가, (2) `category_mismatch`가 미지원/불확실 상태에서 발생하는가, (3) 첫 발견 오류 뒤 다른 질문에도 독립 결함이 있는가다. `fixtures/datasets_p101/dev.jsonl`은 새 합성 5건(지원 3, 정답 HOLD 2)이며 LF SHA-256 `67e706b697f203d4169de75b68edbb12d7d4449d000eda479e6b6c98860b35ad`다. 기존 277행과 ID/template/정규화 원문 동일 0, 최대 문자 3-gram 유사도 0.163이다. 검색 top1은 지원 질문 8/8의 정답 섹션을 노출한다. 같은 합성 코퍼스 주제 공유·독립 인간 gold 검토 부재를 명시한다. P9 holdout/P10 개발 자료를 평가 분모 또는 튜닝에 재사용하지 않는다.

## 제한된 관측

기본 off `MODEL_PHASE_DIAGNOSTICS=1`이고 질문별 구성일 때 `composition_diagnostic`을 schema v2로 기록한다. v1의 `stage`·`question_index`는 그대로 두고 `component_facts`에 최대 3개 인덱스 순서의 서버 계산 값만 추가한다. 각 원소의 허용 필드는 `status` (`SUPPORTED`, `UNSUPPORTED`, `UNCERTAIN`, `unknown`), `action_state` (`absent`, `matching`, `mismatched`, `unknown`), `category_relation` (첫 질문의 제안 category와 `same`, `different`, `unknown`), `evidence_category_relation` (그 질문 검색 top1 문서 category와 `same`, `different`, `unknown`), `selected_citation` (`yes`, `no`, `unknown`)이다. 검증된 구조와 코퍼스 메타데이터에서 계산하며 잘못된 값은 `unknown`으로 좁힌다. 범주 이름·문서/질문/인용 ID·원문·예외·요약은 기록하지 않는다. inner 호출이 중단되면 이미 검증된 구성요소 사실만 기록한다. 이 필드는 관측 전용이며 결합/게이트/명령 선택에 입력되지 않는다. `complete`는 결합 완료일 뿐 PASS가 아니다.

## 실행·중단 조건

먼저 허용 목록·첫 오류 뒤의 두 번째 구성요소·HTTP HOLD/승인 409/샌드박스 POST 0 반례를 검증한다. 이후 `qwen2.5:3b`, seed 42, 온도 0, 30초 제한, 집중 검색/질문별 호출/정확 인용 초안/진단 on으로 **새 개발 5건×3회** 실제 제품 경로를 순차 실행한다. 세 run의 코드 SHA·자료 SHA·모델 digest·프롬프트 SHA·코퍼스 fingerprint·호스트/장치/옵션을 고정해 감사한다. 사례별 stage·모든 component fact·정답 질문 상태·HOLD 사유·승인/인증·무승인 POST/티켓·timeout·지연을 분리한다. 진단 필드의 원문/허용 목록 위반, `unknown`으로 인한 핵심 원인 불가, 무승인 POST·중복 티켓, 정답 HOLD의 PASS는 원인 판정을 중단한다. 여러 독립 결함이 남으면 P11 단일 수정은 보류한다. 설령 한 원인으로 수렴하더라도 P11의 수정 대상·실패 전후 반례·안전 관문은 별도 OpenSpec에 결과 전에 고정한다. 이 개발 진단은 P12 승급 자료가 아니다.
