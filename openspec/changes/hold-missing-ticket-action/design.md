# Design: Missing ticket action gate

## Boundary

FastAPI→로컬 모델 제안→결정론적 게이트→사람 승인→loopback 티켓 API 구조를 유지한다. `ticket_action`은 모델의 제안 데이터이며 서버는 누락 시 생성하지 않는다. 실행·승인·멱등·HTTP 경계는 기존 설계를 따른다.

## State and reason

`ModelProposal` 스키마 검증 뒤 정규화된 payload의 `questions`가 비어 있지 않고 모든 항목의 `status == SUPPORTED`이며 `ticket_action is None`일 때 `NO_TICKET_ACTION` 이유를 추가한다. 질문 인덱스 누락/중복은 기존 `QUESTION_COVERAGE_MISMATCH`를 별도로 유지한다. 한 항목이라도 `UNSUPPORTED`/`UNCERTAIN`이면 기존 질문 보류 이유만 남긴다. 게이트는 이유가 있으면 `HOLD`; `HOLD` 검토 승인 409 및 티켓 POST 0을 기존 서버 경계에서 강제한다.

`ticket_action` 객체의 잘못된 명령·길이·카테고리는 기존 Pydantic 및 `TICKET_ACTION_INVALID`으로 처리한다. 승인 해시에는 정규화된 payload와 실제 도구 인자가 계속 포함된다. 과거 승인 레코드는 변경하지 않으며 새 제안에 적용된다.

## Verification

1. 단위 게이트: 모든 질문 지원+null → `NO_TICKET_ACTION` HOLD, 정상 action → PASS, 미지원+null → HOLD이되 새 이유 없음.
2. HTTP 계약: 누락 action 제안은 HOLD, 승인 409, 실행 409, 샌드박스 POST 0. 정상 제안은 기존 승인·POST/GET 경로 통과.
3. 전체 pytest, Ruff, 기존 계약 평가와 OpenSpec CLI strict. 실제 Ollama 개발셋 관찰은 별도 run/manifest로 보존하고 이전 holdout 5/16과 직접 개선 비교하지 않는다.

CI의 `scripts/validate_openspec.py`는 원본 변경과 새 변경의 필수 파일·요구사항 헤더를 각각 확인하고 OpenSpec CLI strict를 두 변경에 실행한다. CLI가 없으면 기존처럼 exit 2로 실패한다.

평가 보고서의 티켓 성공률은 요약 JSON의 `tool_execution.success_rate`에서 렌더링한다. 기존 렌더러는 `value` 키를 읽어 실제 6/16에도 `N/A`를 표시했다. 변경 전 run 파일은 그대로 보존하고, 별도 렌더 단위 검증과 새 코드의 결과 기록으로 수정 여부를 입증한다.

모델 품질 목표·프롬프트 변경은 이 변경에 포함하지 않는다. 후속 변경은 새 합성 holdout의 버전·해시·분모·목표를 평가 전 고정한다.
