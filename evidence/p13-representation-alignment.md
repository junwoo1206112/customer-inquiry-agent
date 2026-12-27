# P13 대표 수치 정렬·기본값 결정 기록

## 재현

```powershell
python -m pytest tests/test_p13_docs.py -q
python scripts/validate_openspec.py
```

[P13 OpenSpec](../openspec/changes/align-p13-representation/)에 따라 README 결과 표에 [P12.1 holdout 짝 반복](p121-holdout-evaluation.md) 대표 행을 추가하고, `.env.example`에 `RESTRICTED_EVIDENCE_CONTRACT`·`EVIDENCE_CONTRACT_PATH`를 기본 off·draft 계약 주의와 함께 문서화했으며, `tests/test_p13_docs.py`가 최신 상태 문자열·증거 링크 존재와 낡은 "미착수" 문구 부재·계약 draft 상태·기본값 off 정의를 결정론 검사한다.

## 기본값 결정 — `RESTRICTED_EVIDENCE_CONTRACT` off 유지

P13의 결정은 **기본값 변경 없음(off 유지)**이다. 근거: ① 계약 파일이 `policy_status: draft-pending-human-approval`로 사람 정책 승인 전이고 [인터뷰 원장](../docs/INTERVIEW_LEDGER.md)의 정책 범위가 미결정이다 ② P12.1 holdout에서 모델 출력 안정성(`MODEL_INVALID_JSON` 6/8)이 양쪽 설정에서 동일하게 관측돼 계약이 아닌 모델이 품질 병목이다 ③ 합성 8건·같은 사례 짝 반복 2회는 실고객 일반화 근거가 아니다. 기계 관문 통과(잠금·안전·계약 판정 100%·성공 무손실)는 [감사](p121-audit.json)대로 기록되지만 승급 판단의 필요조건일 뿐이다.

기본값을 변경하지 않았으므로 로컬 설치·업그레이드·되돌림 경로 검증은 이번 범위에서 불필요하다(되돌림 상태인 off가 이미 기본값이다). 향후 승급을 결정하면 정책 범위 확정(사람 판단) 뒤 별도 변경으로 설치·업그레이드·되돌림 검증을 먼저 수행한다.

## 공개 카드

공개 포트폴리오 카드의 프로젝트 수치를 P12 판정으로 갱신하고 게시 커밋·공개 화면 검증은 [게시 증거](p13-portfolio-publication.md)에 기록한다. 카드 표현은 기계 관문 통과 수치와 기본 off·모델 병목·합성 소표본 한계를 함께 표시하며 실제 고객 성과·공개 서버 품질로 표현하지 않는다. 프로젝트 저장소의 제품 코드·기본값·계약 파일은 이 변경에서 불변이다.

## 한계

이 기록은 합성 자료·로컬 실행의 표현 정렬이다. 실제 고객 성과·운영 품질·공개 서버 품질을 나타내지 않고, P12.1의 관문 통과를 모델 품질 개선이나 정책 승인으로 해석하지 않는다.
