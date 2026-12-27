# 현재 상태와 다음 작업자 인수 지도

기준: 2026-12-26, `main`의 P11.6 종료 기록까지. 이 문서는 **색인과 실행 순서**다. 기능·구조 계약과 체크박스, 수치는 아래 단일 진실 원천에서 확인한다. 오래된 보고서의 “다음 단계” 문구보다 [최신 페이즈 목록](NEXT_PHASES.md)을 우선한다.

## 1. 지금 무엇이 작동하는가

- 한국어 **자체 작성 합성** 문의를 FastAPI/SQLite에 등록하고 로컬 Ollama `qwen2.5:3b`의 제안, 서버 근거·정책 게이트, 인증된 사람 승인, loopback 샌드박스 티켓 API의 POST/GET까지 실행한다. 자세한 현재 기능 계약은 [inquiry-workflow spec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md), 구성·데이터는 [design](../openspec/changes/build-customer-inquiry-agent/design.md)이다.
- 서버가 승인·권한·멱등·실행 직전 문서 버전과 도구 인자를 검증한다. `HOLD`는 검토 상태이며 성공 답변이나 자동 승인으로 세지 않는다. 모델과 검색 문서는 HTTP 대상·메서드를 정할 수 없다.
- 제품은 **로컬 전용**이다. S1 restricted 모드는 별도 로컬 신뢰 경계이며, D1은 [공개용 계약 검토](D1_PUBLIC_READINESS.md)까지만 완료됐다. 공개 실행 서버는 없다. 실제 고객 데이터·실무 CRM/결제/배송 기능도 없다.
- 기본 경로의 품질 후보 플래그는 off다. P9의 숫자 관문 통과, P11의 연구 종료, GitHub CI 성공 어느 것도 플래그 승급이나 실고객 성능 증거가 아니다.

## 2. 무엇이 완료됐고 무엇이 막혔는가

| 범위 | 현재 판정 | 먼저 읽을 증거 |
| --- | --- | --- |
| R0~R3 · 로컬 MVP/시연/정적 포트폴리오 | 구현·검증 완료. 영상은 고정 fixture 흐름이고 실제 모델 품질과 분리한다. | [R3 게시 증거](../evidence/r3-publication.md), [README](../README.md) |
| Q1·Q2, P0~P4 · 안전/평가 무결성/로컬 노출 | 보강 완료. Q2 재제안은 품질 승급 실패로 기본 off. | [후속 작업 목록](../openspec/changes/harden-quality-evidence/tasks.md), [Q2 평가](../evidence/q2-reproposal-evaluation.md), [P4 노출](../evidence/p4-local-exposure-readiness.md) |
| P5~P7 · 검색/출력/대기 후보 | 각 평가 완료, 승급 관문 미달, 기본 off. | [P5](../evidence/p5-focused-retrieval-evaluation.md), [P6](../evidence/p6-structured-output-evaluation.md), [P7](../evidence/p7-model-wait-evaluation.md) |
| P8~P9 · 원인 진단/짝 평가 | P9 새 합성 holdout의 사전 숫자 관문은 통과했지만 정답 HOLD 이유와 지원 사례 오류 때문에 기본 off. | [P9 결과](../evidence/p9-locked-holdout-evaluation.md) |
| P10~P11.6 · 혼합 실패 진단/국소 후보 | P11 연구는 **종료**, 제품 후보·품질 개선·P12 준비는 **미확정/false**. 안전 HOLD와 정확한 미지원 이유를 분리한다. | [P11 종료 판정](../evidence/p11-research-closure.md), [잠긴 6감사 JSON](../evidence/p11-closure.json), [P11.5 원시 감사](../evidence/p115-isolated-action-confirmation.md) |
| S1 · 제한 로컬 모드 / D1 · 공개 서버 | S1 제한 로컬 경계 완료; D1 계약·준비 검토 완료, 실제 공개 배포 보류. | [S1](../evidence/s1-local-trust-boundary.md), [D1](D1_PUBLIC_READINESS.md) |
| P12.0 → P12.1 → P13 | **미착수**. P12.0 제한 근거 계약의 정책 범위와 새 개발 관문이 먼저다. | [최신 페이즈 목록](NEXT_PHASES.md), [후속 tasks](../openspec/changes/harden-quality-evidence/tasks.md) |

## 3. 다음 작업: P12.0의 진입 조건

1. [인터뷰 원장](INTERVIEW_LEDGER.md)에 **사람이 결정할 정책 범위**를 미결정으로 유지한다. 합성 데모에서 어떤 질문 유형·적용 조건·직접 답하는 근거 문장을 계약으로 인정할지, 어떤 범위에서만 “미지원”을 확정할지 명시해야 한다. 현재 합성 코퍼스와 AI A/B/C 검토는 인간 정책 승인 또는 독립 gold 심사가 아니다. 답이 없으면 설계·반례 준비는 가능하지만 의미적으로 승인된 정책으로 확정하거나 후보를 승급하지 않는다.
2. 제품 경계를 바꾸기 **전에** 새 OpenSpec의 `proposal.md`, `specs/.../spec.md`, `design.md`, `tasks.md`, `.openspec.yaml`과 [원래 spec/design/tasks](../openspec/changes/build-customer-inquiry-agent/) 및 [HANDOFF](HANDOFF.md)를 함께 갱신한다. P11.6의 [종료 설계](../openspec/changes/close-p11-mixed-failure-loop/design.md)는 방향이지 P12.0의 구현 계약이 아니다.
3. 범위 밖/애매함/상충은 HOLD, 사람 승인·기존 게이트·loopback 샌드박스는 그대로 둔다. 검색 top1, 인용 문자 일치, 모델 `SUPPORTED` 출력만으로 질문의 의미적 지원 여부를 확정하지 않는다. 서버가 필드를 보충해 티켓 수만 늘리는 방식도 금지한다.
4. 새 합성 **개발** 자료와 기준/후보·안전·정확한 HOLD 사유·질문별 근거·초안/요약 의미·timeout·p95 관문을 **결과 전에** 잠근다. 개발 관문 뒤에만 P12.1의 별도 새 holdout을 만든다. P9 holdout 또는 P11 개발·제외 run을 승급 분모로 재사용하지 않는다.

## 4. 읽기·재현 순서

```powershell
git status --short --branch
python scripts/close_p11.py
python -m pytest -q
python scripts/check_local_exposure.py
python scripts/validate_openspec.py
```

`close_p11.py`의 표준 출력은 기존 여섯 **감사 JSON의 LF SHA와 판정·안전 체크**를 재검산한다. 원시 Ollama/HTTP를 재실행하지 않는다. `pytest`는 결정론적 테스트이며 실제 모델 smoke는 별도 opt-in이다. OpenSpec 구조 검사와 CLI strict는 다르다. 현재 [원격 CI](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52096987572)는 Python 전체 테스트, Compose 노출 검사, OpenSpec CLI 2.4.1 strict에 성공했으며 실제 Ollama 모델 평가를 실행하지 않는다.

실제 모델 평가를 새로 시작할 때는 dataset LF SHA, 모델 digest, 프롬프트·코퍼스·코드 SHA, seed·온도·timeout, 동일 실행 환경과 원시 run을 결과 전에 잠근다. P11.4의 첫 timeout run, P11.3의 최초 재등록 전 run, P10.2의 표시 오류 예비 run은 공식 분모에서 제외돼 보존된 자료다. 정확한 제외 사유와 경로는 [페이즈 목록](NEXT_PHASES.md)과 각 감사 보고서를 따른다.

## 5. 소유 문서와 구현 위치

| 질문 | 열어 볼 곳 |
| --- | --- |
| 기능과 데이터 계약 | [원래 spec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md), [design](../openspec/changes/build-customer-inquiry-agent/design.md) |
| 완료 체크와 후속 순서 | [원래 tasks](../openspec/changes/build-customer-inquiry-agent/tasks.md), [후속 tasks](../openspec/changes/harden-quality-evidence/tasks.md), [NEXT_PHASES](NEXT_PHASES.md) |
| 모델 출력·질문별 결합·게이트·승인 | `app/providers.py`, `app/per_question.py`, `app/gate.py`, `app/service.py` |
| P11 판정 코드·원본 | [종료 도구](../scripts/close_p11.py), [종료 JSON](../evidence/p11-closure.json), `evidence/p11*-audit.json`, `evidence/runs/p115-final-*` |
| 정책 미결정·이전 결정 이유 | [인터뷰 원장](INTERVIEW_LEDGER.md), [상세 인수 기록](HANDOFF.md) |
| 검증·CI | [검증기](../scripts/validate_openspec.py), [CI 설정](../.github/workflows/ci.yml), [최신 성공 run](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52096987572) |

현재 기록은 기존 합성 자료와 로컬 실행에 한정된다. 이전 Agent/DocumentOps 또는 다른 데이터셋의 성과를 이 프로젝트에 합산하지 않는다.
