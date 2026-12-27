# P15 공개 카드 게시·검증 기록

## 게시

카드 저장소 `junwoo1206112.github.io` `main`에 커밋 `ce13d13`(2026-12-28)을 게시했다: `script.js`의 고객 문의 에이전트 카드를 최종 상태로 갱신하고 `index.html`·`portfolio.html`의 `script.js?v=10`→`?v=11` 캐시 무효화(저장소 기존 패턴).

갱신 내용: 요약을 "서버 소유 제한 근거 계약·컴포넌트 수리가 기본 활성. 계약 밖 질문은 결정론 HOLD로 사람 검토, 계약 내는 인용 기반 답변+티켓"으로 바꾸고, 상세에 소유자 승인(2026-12-27)·5유형 답변 허용·`OUT_OF_EVIDENCE_CONTRACT` 사람 검토·수리 재시도의 전체 게이트 재검증·두 holdout 관문 통과를 명시했다. 대표 링크를 [P14.1 결합 평가](p141-combined-evaluation.md)로 갱신했다. 이전 "기본값은 off" 문구와 P12.1 링크는 제거됐다. 실제 고객 성과·공개 서버 품질 표현은 유지하지 않는다.

## 공개 화면 검증 (2026-12-28)

앱 내 Chromium 브라우저로 `https://junwoo1206112.github.io/portfolio.html`을 열고 배포 반영(재시도 4회) 뒤 DOM을 검증했다.

- 카드 요약·상세가 갱신 문구("기본 활성"·`OUT_OF_EVIDENCE_CONTRACT`·"사람 검토")로 렌더링됨(본문 텍스트 확인)
- "P14.1 holdout 평가" 링크 href = `https://github.com/junwoo1206112/customer-inquiry-agent/blob/main/evidence/p141-combined-evaluation.md` 확인, 이전 "P12.1 holdout 평가" 링크 부재 확인
- 브라우저 콘솔 오류 0

## 한계

- 스크린샷은 데스크톱 앱 창 가시성 제약으로 취득하지 못했다(P13과 동일). 카드 레이아웃·반응형 CSS는 변경하지 않았고(텍스트·링크만 교체) 기존 [F1 게시 검증](f1-portfolio-publication.md)의 화면 증거를 유지한다.
- Pages 배포 반영까지 재시도 4회가 필요했다(푸시 후 약 2분). 이 기록은 합성 자료 프로젝트의 표현 정렬이며 실제 고객 성과가 아니다.
