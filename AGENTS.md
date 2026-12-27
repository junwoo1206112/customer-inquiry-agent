# 작업자 공통 지침

이 저장소는 P12~P16 완결·종결 상태다(2026-12-28). 제한 근거 계약(`owner-approved-2026-12-27`, 기본 on)과 컴포넌트 수리(기본 on)가 활성이며 새 작업은 [PROJECT_STATE](docs/PROJECT_STATE.md)의 재검토 조건(공개 배포 재요청·검토자 확보·구현 경계 변경)이 성립할 때만 별도 OpenSpec으로 시작한다. 첫 작업 전에 `docs/PROJECT_STATE.md`, `README.md`, `docs/INTERVIEW_LEDGER.md`, `docs/KNOWN_LIMITS.md`, `openspec/changes/build-customer-inquiry-agent/` 전체를 읽는다. 기존 Agent나 DocumentOps의 이미 입증된 결과를 새 프로젝트 결과로 복사하지 않는다.

## 단일 진실 원천

- 기능 계약: `openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md`와 P12~P16 라인 변경본들(`restrict-evidence-contract-scope` 등)
- 구조와 데이터 계약: `openspec/changes/build-customer-inquiry-agent/design.md`
- 구현 상태·종결 판정: 각 페이즈 OpenSpec `tasks.md`와 `docs/NEXT_PHASES.md`·`docs/HANDOFF.md`
- 한계·재검토 조건: `docs/KNOWN_LIMITS.md`·`docs/INDEPENDENT_REVIEW_PROTOCOL.md`
- 검증 수치와 증거: 구현 뒤 `evidence/`의 명시적 산출물

요구사항이 바뀌면 코드보다 먼저 spec·design·tasks를 함께 수정하고 `docs/HANDOFF.md`에 이유와 영향 범위를 적는다. 체크박스는 재현 가능한 명령과 결과가 있을 때만 완료로 표시한다. 사람의 정책 판단이 필요한 미결정은 `docs/INTERVIEW_LEDGER.md`에 기록하고 임의로 사실로 확정하지 않는다.

## 구현 경계

- Python/FastAPI, SQLite, 로컬 Ollama 1종, 단일 티켓 샌드박스 API를 기본안으로 둔다. 다른 구성은 근거와 테스트 계획을 먼저 설계에 반영한다.
- 실제 개인 정보, 실고객 문의, 외부 실무 시스템, 실제 발송·결제 기능을 추가하지 않는다.
- 모델 출력과 검색 문서로 직접 HTTP를 호출하지 않는다. 검증된 서버 명령만 도구를 실행한다.
- API 대상은 기본적으로 loopback의 샌드박스만 허용한다. 임의 URL, 프록시, 리다이렉트는 차단한다.
- 승인·권한·멱등·상태 변경 검사는 서버에서 수행한다. UI 숨김은 보안 경계가 아니다.
- `HOLD`는 사람에게 검토가 필요한 상태이며 성공 답변이나 자동 승인으로 세지 않는다.

## 검증과 공개

- 결정론적 단위 테스트, HTTP 계약 테스트, 실제 로컬 모델 평가를 분리한다.
- 모델명·digest·프롬프트/문서 버전·코드 SHA·평가셋 버전을 run manifest에 남긴다.
- 합성 데이터 결과를 실제 고객 성과나 현업 자동화 효과로 포장하지 않는다.
- 비밀키, 실제 개인 정보, 로컬 SQLite 파일은 Git에 넣지 않는다.
