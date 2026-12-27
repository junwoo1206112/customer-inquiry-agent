# P17 설계 — from_env 기본값 결함 수정·실행 경로 검증·인수 문서 정리

## 결함과 수정

`app/config.py`의 `Settings.from_env()`가 `model_component_repair=_env_bool("MODEL_COMPONENT_REPAIR")`·`restricted_evidence_contract=_env_bool("RESTRICTED_EVIDENCE_CONTRACT")`를 기본값 인자 없이 호출해, `_env_bool`의 기본 False가 승급된 데이터클래스 기본값 True를 덮어썼다. 로컬 실행기(`scripts/run_local.py`)는 `.env` 파일을 읽지 않고 프로세스 환경만 전달하므로 환경변수 미설정 실행에서 두 기능이 꺼졌다. 수정은 두 호출에 명시적 기본값 True를 전달하는 것뿐이며 게이트·계약·수리 동작 코드는 불변이다.

## 검증

1. **동작 테스트**(기존 소스 문자열 검사 교체·보강): 환경변수 삭제 상태의 `Settings.from_env()`가 두 flag 모두 True, 명시적 `=0`에서 False임을 단언한다.
2. **실제 구성 경로**: `create_app(Settings.from_env())`(환경변수 삭제)로 계약 밖 문의가 `OUT_OF_EVIDENCE_CONTRACT` HOLD가 되는지 서비스 수준에서 검증한다.
3. **실행기 실측**: 수정 후 로컬 실행기(`--provider fixture`)를 실제로 띄워 health·계약 밖 HOLD 사유를 HTTP로 확인하고 결과를 인수 문서에 기록한다.

## 인수 문서 정리

- [NEXT_PHASES](../../docs/NEXT_PHASES.md)의 "다음 작업자·LLM 시작 순서"를 종결 상태·재검토 조건 중심으로 재작성한다(낡은 "다음은 P12.1 …" 문구 제거).
- [후속 작업 목록](../harden-quality-evidence/tasks.md)에서 P12.0·P12.1·P13 항목은 이를 완료한 변경·증거 링크와 함께 체크하고, D1 조건부 3건(공개 실행 계획·운영 검증·배포 증거)은 미체크로 남기며 P16 보류 판정 주석을 단다.
- 문서 정합성 테스트에 낡은 문구 금지·체크 상태 단정을 추가해 회귀를 막는다.

## 영향 범위

`app/config.py`(`_env_bool` 호출 2곳에 기본값 인자), `tests/test_p13_docs.py`(동작 기반 기본값 테스트로 교체·문서 needle 보강), `docs/NEXT_PHASES.md`, `openspec/changes/harden-quality-evidence/tasks.md`, 인수·원장 기록. 게이트·계약·수리·승인·도구·바인딩은 불변.
