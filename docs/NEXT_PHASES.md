# 남은 구현 페이즈 — P9 평가 이후

기준: 2026-12-21, [P9 잠긴 합성 평가](../evidence/p9-locked-holdout-evaluation.md), 사전 등록 커밋 `5233e19`, 결과 커밋 `b929e20`. P9는 매 반복 기준선 검증 티켓 0/3→후보 2/3, 후보 timeout 0, 정답 HOLD 승인·POST·티켓 0으로 **사전 수치 관문을 통과**했다. 후보의 지원 문의 1건과 정답 HOLD 문의 1건은 각각 두 번 모두 `MODEL_INVALID_JSON`으로 보류됐다. 미지원 질문을 정확히 분류한 증거가 없어 `FOCUSED_RETRIEVAL`, `MODEL_PER_QUESTION`, `MODEL_QUOTE_DRAFT`의 **제품 기본값은 모두 off**다. 현재 공개 실행 서버는 없다.

완료 상태의 단일 진실 원천은 [품질·안전 OpenSpec 작업 목록](../openspec/changes/harden-quality-evidence/tasks.md), 기능 계약은 [원래 OpenSpec](../openspec/changes/build-customer-inquiry-agent/specs/inquiry-workflow/spec.md), 수치 원본은 [P9 감사 JSON](../evidence/p9-locked-comparison.json)과 `evidence/runs/p9-*`다. 아래의 P10~P13은 **계획**이며 완료 체크가 아니다. 새 기능이나 수용 기준은 해당 페이즈의 별도 OpenSpec spec/design/tasks에 결과보다 먼저 고정한다.

## 실행 순서

| 순서·상태 | 목적과 범위 | 시작·완료 기준 |
| --- | --- | --- |
| **P10 · 다음 권장** | `MODEL_INVALID_JSON`의 경계를 분리한다. 새 합성 **개발** 사례에서 하위 Ollama 응답 형식, 질문별 category/명령 일치, 서버 결합·길이 실패를 원문·비밀 없는 허용 목록 코드로 구분한다. 지원 질문 실패와 정답 HOLD의 이유 정확도를 따로 판정한다. | 먼저 새 OpenSpec에 관측 필드·반복 횟수·중단 조건을 고정한다. 결정론적 결합 반례·HTTP 회귀와 실제 로컬 모델 반복을 구분하고 코드 SHA·모델 digest·자료 SHA·사례별 원인·승인/POST/티켓을 기록한다. 원인이 하나로 좁혀지지 않으면 P11 후보를 선택하지 않는다. |
| **P11 · P10 판정 뒤** | 확인된 **한 원인**에 대한 기본 off 수정 후보를 구현한다. 예컨대 질문별 결합 실패가 확인될 때만 해당 결합 계약을 고친다. 별도로 정답 HOLD가 오류 차단인지 의미적 미지원 판별인지 검증하고, 인용 전문 초안의 읽기 편함을 검토한다. | 새 OpenSpec의 실패 전후 반례, 서버 게이트·승인·멱등·HOLD·loopback 보존, 새 개발 사례 반복과 질문별 정답 근거/사유, 지연·안전 결과가 필요하다. 진단 결과가 서로 다른 결함이면 변경을 분리한다. 인간 정답/가독성 검토가 없으면 그 부재를 명시한다. |
| **P12 · P11 개발 관문 뒤** | 후보와 성공·정답 HOLD **사유**, 질문별 근거, 무승인 POST·중복, timeout·p95 수치를 **결과 전에** 잠그고 새 합성 holdout에서 현재 기본값과 실제 모델·샌드박스 짝 반복을 수행한다. | P9의 4건과 과거 공개 holdout을 후보 튜닝·승급 분모로 재사용하지 않는다. 새 자료 LF SHA, 중복 위험, 동일 코드/모델/프롬프트/코퍼스/장치·원시 run·기계 감사·원격 CI를 남긴다. 안전 또는 사전 품질 관문이 실패하면 기본 off를 유지한다. |
| **P13 · P12 판정 뒤** | README·인수 문서·포트폴리오의 대표 수치와 재현 경로를 실제 판정에 맞춘다. 기본값 변경을 결정했다면 로컬 설치·업그레이드·되돌림 경로를 검증한다. | 합성·로컬·샌드박스·표본·실패 사례를 함께 표시한다. 실제 고객 성과나 공개 서버 품질로 표현하지 않는다. 공개 카드 변경은 해당 변경의 게시·화면 증거를 남긴다. |
| **D1 · 별도 범위 결정 시에만** | [공개 실행 준비 계약](D1_PUBLIC_READINESS.md)의 접속 주체·호스팅·운영 책임과 인증/인가·TLS·요청 제한·비밀·네트워크 격리·저장/복구·모델 품질을 실제 환경에서 검증한 뒤 배포 여부를 정한다. | 사용자는 현재 실제 공개 배포를 보류했다. 로컬 S1 또는 정적 Pages 카드가 공개 서버 증거는 아니다. 실제 고객 자료와 외부 실무 시스템은 현 범위 밖이다. |

P10과 P11의 진단·개발 성공은 P12 승급 증거가 아니다. P12에서 사전 수치 관문을 통과해도 P9처럼 이유 정확도와 사용자용 답변 품질이 남으면 기본값을 유지할 수 있다. A(모델/게이트), B(자료/재현), C(안전/인수)는 AI 역할별 교차 검토이며 독립 인간 전문가 심사가 아니다.

## 다음 작업자·LLM 시작 순서

1. `git status`, [README](../README.md), [P9 결과와 원시 경로](../evidence/p9-locked-holdout-evaluation.md), [인터뷰 원장](INTERVIEW_LEDGER.md), [HANDOFF](HANDOFF.md), [원래 설계](../openspec/changes/build-customer-inquiry-agent/design.md)·[후속 작업 목록](../openspec/changes/harden-quality-evidence/tasks.md)을 읽는다.
2. P10의 관측 범위·개발 자료·반복·안전 중단 조건을 새 OpenSpec에 고정하고 HANDOFF에 이유와 영향을 기록한다. P9 holdout은 원인 수정을 위한 조정 자료로 사용하지 않는다.
3. 결정론적 단위/HTTP 테스트, 실제 로컬 Ollama 실행, 원시 감사, 원격 Python·Compose·OpenSpec strict CI를 분리해 기록한다. 사람의 정책 판단이나 독립 정답 검토가 필요한 항목은 [인터뷰 원장](INTERVIEW_LEDGER.md)에 미결정으로 남긴다.
