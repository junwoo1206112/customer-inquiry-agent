# 현재 상태와 다음 작업자 인수 지도

기준: 2026-12-28, `main`의 P15 완결 기록까지. 이 문서는 **색인과 실행 순서**다. 기능·구조 계약과 체크박스, 수치는 아래 단일 진실 원천에서 확인한다. 오래된 보고서의 “다음 단계” 문구보다 [최신 페이즈 목록](NEXT_PHASES.md)을 우선한다.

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
| P12·P13·P14·P15 라인 완결 (계약·수리 기본 on) | P12.0 실패→P12.0.1·P12.1 통과→P13 정렬→P14·P14.1 통과→P14.2 수리 승급→P15 소유자 정책 확정·계약 승급까지 기록됨. 계약 상태 `owner-approved-2026-12-27`. | [P12.1](../evidence/p121-holdout-evaluation.md), [P14.1](../evidence/p141-combined-evaluation.md), [원장](INTERVIEW_LEDGER.md), [최신 페이즈 목록](NEXT_PHASES.md) |

## 3. 다음 작업: 남은 사람 결정 세 가지

P12·P13·P14·P15 라인이 완결됐다. 소유자의 2026-12-27 정책 확정으로 계약은 `owner-approved-2026-12-27`·기본 on이고 수리도 기본 on이다(각각 되돌림 `RESTRICTED_EVIDENCE_CONTRACT=0`·`MODEL_COMPONENT_REPAIR=0`). 데모 기본 경로는 "검토된 5유형만 인용 기반 답변+티켓, 나머지는 결정론 HOLD+사람 승인"이다.

1. **D1 공개 실행 서버**: [D1 준비 계약](D1_PUBLIC_READINESS.md)의 미충족 조건(접속 주체·호스팅·운영 복구·모델 품질 관문)을 충족할지 결정한다. 현재는 실제 공개 배포 보류.
2. **독립 인간 gold 검토**: 합성 평가 정답의 외부 검증 도입 여부. 현재 모든 수치는 "자체 작성 합성 평가"다.
3. **모델 능력 경계**: 수리 후에도 남는 `repair_invalid`(P14 3/5·P14.1 3/4)는 모델의 컴포넌트 계약 준수 능력 한계다. 모델 교체·프롬프트 재설계 등 구현 경계 변경은 별도 결정 후 새 라인으로만 진행한다.

`datasets_p121`·`datasets_p140`·`datasets_p141` 자료는 모두 소비됐다. 계약 바인딩·정책 변경 평가에는 새 잠긴 자료·별도 OpenSpec·결과 전 사전 등록이 필요하다.

## 4. 읽기·재현 순서

```powershell
git status --short --branch
python scripts/close_p11.py
python scripts/validate_p120_dataset.py
python scripts/validate_p1201_dataset.py
python scripts/audit_p120_runs.py --baseline evidence/runs/p120-baseline-1 evidence/runs/p120-baseline-2 evidence/runs/p120-baseline-3 --candidate evidence/runs/p120-candidate-1 evidence/runs/p120-candidate-2 evidence/runs/p120-candidate-3 --output evidence/p120-audit.json
python scripts/audit_p1201_runs.py --baseline evidence/runs/p1201-baseline-1 evidence/runs/p1201-baseline-2 evidence/runs/p1201-baseline-3 --candidate evidence/runs/p1201-candidate-1 evidence/runs/p1201-candidate-2 evidence/runs/p1201-candidate-3 --output evidence/p1201-audit.json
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
| P12.0 계약·판정 | [계약 파일](../fixtures/evidence_contract.json), [감사기](../scripts/audit_p120_runs.py), [감사 JSON](../evidence/p120-audit.json), `evidence/runs/p120-*`, [판정](../evidence/p120-restricted-evidence-evaluation.md) |
| P12.0.1 순서 수정·판정 | [감사기](../scripts/audit_p1201_runs.py), [감사 JSON](../evidence/p1201-audit.json), `evidence/runs/p1201-*`, [판정](../evidence/p1201-gate-order-evaluation.md) |
| P12.1 holdout·판정 | [감사기](../scripts/audit_p121_runs.py), [감사 JSON](../evidence/p121-audit.json), `evidence/runs/p121-*`, [판정](../evidence/p121-holdout-evaluation.md) |
| P13 표현 정렬·기본값 결정 | [판정 기록](../evidence/p13-representation-alignment.md), [게시 증거](../evidence/p13-portfolio-publication.md), [문서 정합성 테스트](../tests/test_p13_docs.py) |
| 정책 미결정·이전 결정 이유 | [인터뷰 원장](INTERVIEW_LEDGER.md), [상세 인수 기록](HANDOFF.md) |
| 검증·CI | [검증기](../scripts/validate_openspec.py), [CI 설정](../.github/workflows/ci.yml), [최신 성공 run](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52096987572) |

현재 기록은 기존 합성 자료와 로컬 실행에 한정된다. 이전 Agent/DocumentOps 또는 다른 데이터셋의 성과를 이 프로젝트에 합산하지 않는다.
