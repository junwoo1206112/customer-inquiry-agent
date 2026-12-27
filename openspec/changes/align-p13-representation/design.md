# P13 설계 — 표현 정렬과 기본값 결정

## 문서 정렬

README의 검증 결과 표에 P12.1 holdout 짝 반복 대표 행을 추가한다: 계약 밖 gold 질문 7/7의 `OUT_OF_EVIDENCE_CONTRACT` 100%(양 반복), 성공 무손실(기준선 PROPOSED gold 사례 후보 유지), PROPOSED 1/8·티켓 1(양쪽 동일), 모델 `MODEL_INVALID_JSON` 6/8(양쪽 동일·계약 무관 병목), 무승인 POST 0·중복 0·timeout 0·p95 ≤4771.63ms, 기본 off 유지. 낡은 문구는 P12 기록에서 이미 제거됐고, `tests/test_p13_docs.py`가 최신 상태 문자열·증거 링크 존재와 "미착수" 문구 부재를 결정론 검사해 회귀을 막는다.

## 기본값 결정

`RESTRICTED_EVIDENCE_CONTRACT` 기본값은 **off 유지**를 P13의 결정으로 기록한다. 근거: ① 계약 파일이 `policy_status: draft-pending-human-approval`로 사람 정책 승인 전이다 ② 이번 holdout에서 모델 출력 안정성(`MODEL_INVALID_JSON` 6/8)이 계약과 무관한 병목으로 관측됐다 ③ 합성 8건·같은 사례 짝 반복 2회는 실고객 일반화 근거가 아니다. 기본값을 변경하지 않았으므로 로컬 설치·업그레이드·되돌림 경로 검증은 불필요하며, 되돌림 상태(off)가 이미 기본값이다. `.env.example`에 flag와 draft 계약 주의를 문서화한다.

## 공개 카드

`junwoo1206112.github.io` 저장소의 프로젝트 카드를 P12 판정으로 갱신한다. 카드에는 기계 관문 통과 수치(사유 100%·성공 무손실)와 함께 기본 off·모델 병목·합성 소표본 한계를 병기하고 실제 고객 성과·공개 서버 품질 표현을 쓰지 않는다. 게시는 카드 저장소 커밋 SHA·공개 URL·1440/390px 화면 검증을 `evidence/p13-portfolio-publication.md`에 기록한다. 프로젝트 저장소의 제품 동작·기본값은 변경하지 않는다.

## 영향 범위

`README.md`, `.env.example`, `tests/test_p13_docs.py`, `evidence/p13-representation-alignment.md`, `evidence/p13-portfolio-publication.md`, 원장·인수·페이즈 문서, 외부 카드 저장소의 카드 파일. 제품 코드·기본값·계약 파일은 불변이다.
