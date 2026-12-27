# P13 공개 카드 게시·검증 기록

## 게시

카드 저장소 `junwoo1206112.github.io` `main`에 두 커밋을 게시했다.

| 커밋 | 내용 |
| --- | --- |
| `b0e5772` | `script.js`의 고객 문의 에이전트 카드를 P12.1 판정으로 갱신(요약·상세·"P12.1 holdout 평가" 링크) |
| `13cbf56` | `index.html`·`portfolio.html`의 `script.js?v=9`→`?v=10` 캐시 무효화(저장소 기존 패턴) |

갱신 내용: 요약 "P12.1 잠긴 holdout 짝 반복에서 계약 밖 사유 7/7·성공 무손실 통과, 모델 JSON 실패 6/8로 기본 off 유지", 상세에 제한 근거 계약(P12 라인·기본 off)의 기계 관문 통과와 모델 JSON 실패 6/8·정책 미결정·소표본 근거, "P12.1 holdout 평가" 링크 → `evidence/p121-holdout-evaluation.md`. 기존 "최신 모델 평가"(P7 1/16) 표현은 제거했다. 카드는 실제 고객 성과·공개 서버 품질로 표현하지 않는다.

## 공개 화면 검증 (2026-12-27)

앱 내 Chromium 브라우저로 `https://junwoo1206112.github.io/portfolio.html`·`/index.html`을 열고 배포 반영(재시도 3회) 뒤 DOM을 검증했다.

- 카드 요약·상세가 갱신 문구로 렌더링됨(접근성 스냅샷·DOM 텍스트 확인)
- "P12.1 holdout 평가" 링크 href = `https://github.com/junwoo1206112/customer-inquiry-agent/blob/main/evidence/p121-holdout-evaluation.md` 확인
- 이전 "최신 모델 평가" 링크 라벨 부재 확인
- 브라우저 콘솔 오류 0

## 한계

- 1440/390px 스크린샷은 이번 세션의 데스크톱 앱 창 가시성 제약으로 취득하지 못했다. 카드 레이아웃·반응형 CSS는 변경하지 않았고(데이터 텍스트와 링크만 교체) 기존 [F1 게시 검증](f1-portfolio-publication.md)의 화면 증거를 유지한다.
- Pages 배포 반영까지 재시도 3회가 필요했다(푸시 후 약 2분). 이 기록은 합성 자료 프로젝트의 표현 정렬이며 실제 고객 성과가 아니다.
