# D1 공개 실행 준비 검토 — 배포 보류

**P16 갱신 (2026-12-28):** 소유자 위임 판정으로 **보류 유지**가 확정됐다. 제한 근거 계약(`owner-approved`, 기본 on)과 컴포넌트 수리(기본 on)가 P15·P14.2부터 활성이지만 이 문서의 기술적 관문(실제 URL·접속 주체·호스팅·운영 복구·인증/인가·TLS)은 여전히 미충족이며, 실제 공개 배포를 다시 원할 때만 별도 OpenSpec으로 재검토한다. 아래는 당시(2026-12-19~22) 검토 기록이다.

사용자는 이번 일괄 작업의 D1 범위를 **공개용 계약·검증까지, 실제 배포는 보류**로 정했다. [D1 OpenSpec](../openspec/changes/prepare-public-runtime/)은 공개 데모를 가정한 위협·수용 관문이다. 현재 URL/접속 주체/호스팅/보존 기간·운영 책임이 정해지지 않았고, 외부 접근을 허용하는 설정을 적용하지 않는다. 실제 고객 문의와 실무 시스템은 범위 밖이다.

이번 단계에서 위협·검증 항목은 고정했다. 요청 제한 수치, 모델 동시성/비용 한도, 보존/복구 목표, 공개용 품질 수용 수치는 접속 대상·호스팅이 정해지지 않아 **미결정**이다. [P9 새 합성 평가](../evidence/p9-locked-holdout-evaluation.md)는 수치 관문을 통과했지만 `MODEL_INVALID_JSON`의 원인·정답 HOLD 이유 정확도가 남아 제품 기본값은 off다. 이를 D1 구현/배포 수용 기준으로 완료 표시하지 않는다.

| 관문 | 현재 상태 | 완료에 필요한 독립 증거 |
|---|---|---|
| 접속 대상·소유권/역할 | 미결정. S1은 단일 검토자 로컬 모드 | 사용 주체·계정/소유권·역할표, 타인 문의 HTTP 반례 |
| 브라우저/API 보안 | S1의 로컬 인증·CSRF만 검증 | 공개 TLS/`Secure` 쿠키·세션 폐기·로그인 제한, 전 경로 인증/인가 HTTP 테스트 |
| 입력/남용 | 합성 표지 자기 선언과 제한 PII 패턴 | 합성 전용 운영 통제, 사용자/출처별 rate limit·모델 동시성/자원 한도 반례 |
| 내부 서비스·비밀 | 로컬 loopback/Compose 호스트 게시 검사 | 호스팅 TLS/프록시·샌드박스/Ollama 격리, 비밀 공급·회전/접근권한 실측 |
| 영속성·복구 | 로컬 SQLite/멱등/재조정 계약 | 배포 환경 백업·복원·장애 재조정·감사 일치·롤백 실습 |
| 모델 품질 | [P9 새 합성 4건×2쌍](../evidence/p9-locked-holdout-evaluation.md)의 사전 수치 관문은 통과했으나 지원/정답 HOLD 각 1건이 `MODEL_INVALID_JSON`으로 끝나 이유 정확도 미입증·기본 off. 공개용 품질 기준도 미결정 | [P10~P13 계획](NEXT_PHASES.md)의 원인 분리·수정·새 잠긴 평가·인수 결과와 별도 공개 환경의 품질/남용 수용 수치 |
| 실제 공개 배포 | 사용자 요청으로 보류 | 위 관문 통과 후 별도 호스트/운영 결정과 배포·롤백·공개 URL 확인 |

계약의 구조/엄격 검사는 `python scripts/validate_openspec.py`와 원격 OpenSpec CLI strict CI로 확인한다. `python scripts/check_local_exposure.py`는 gateway `127.0.0.1:8000`만 게시·샌드박스 미게시, `docker compose config --quiet`는 exit 0이었다. S1 합성 HTTP 반례는 [S1 증거](../evidence/s1-local-trust-boundary.md)를 따른다. 이 검증은 공개 서버의 외부 HTTP·운영 복구·품질 수용 시험을 대체하지 않는다. **D1 준비 판정은 현재 보류이며 공개 배포 완료 체크박스는 비어 있다.**

[Actions run 50733274409](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50733274409)는 D1 OpenSpec strict·Python/Compose 로컬 검사를 통과했다. 공개 HTTP/운영/품질 관문과 배포는 실행하지 않았다.
