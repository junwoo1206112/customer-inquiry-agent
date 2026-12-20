# Tasks: local exposure and public readiness

- [x] 지원되는 네이티브 실행기의 비loopback `--host`를 자식 프로세스 기동 전에 거부한다. (`python -m pytest -q tests/test_p4_local_exposure.py`, 위험 주소 exit 2·Popen 0)
- [x] Compose 컨테이너 내부 wildcard 예외를 명시하고 최종 Compose 호스트 게시 주소·샌드박스 미게시를 검사한다. (`python scripts/check_local_exposure.py` exit 0, 외부/추가 게시·host network 변조 거부)
- [x] 정상·변조된 설정, 승인/HOLD 회귀, 실제 로컬 Compose 구성·런타임을 검증하고 증거를 남긴다. (`evidence/p4-local-exposure-readiness.md`, 실제 Docker build/healthy/127.0.0.1 게시·재시작 보존, 최종 계약 22/22)
- [x] 공개 배포 준비 공백을 근거와 함께 기록하고 README·HANDOFF·원장·원격 CI 결과를 갱신한다. (최신 가드 커밋 `338ca179c55e6a394f096d2b303e222bd4774c12`, [Actions run 50616306782](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50616306782) `completed/success`)

완료는 재현 명령·결과·코드 커밋·원격 CI 확인 뒤에만 표시한다. 공개 서버 배포는 이 변경의 완료 조건이 아니다.
