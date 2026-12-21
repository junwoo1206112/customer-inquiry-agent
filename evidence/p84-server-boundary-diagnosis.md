# P8.4 로컬 Ollama 서버 경계 판별

## 사전 계약·실행 조건

[P8.4 OpenSpec](../openspec/changes/trace-local-ollama-boundaries/)에서 정확한 Gin 접근 로그 행만 허용하고 원시 로그·프롬프트·모델 출력·헤더/주소를 저장하지 않는 조건을 결과 전에 고정했다. Windows Ollama 0.40.25의 기존 server.log를 읽었고 디버그 로깅은 켜지 않았다. [Ollama 공식 로그 위치](https://docs.ollama.com/troubleshooting)는 Windows의 LOCALAPPDATA/Ollama/server.log를 설명한다. 이 파일을 Git에 복사하지 않았다.

제품 실행은 코드 커밋 2fcb1abd60c8e78800d3f6eae01ee65b65eda77a, code SHA tree-sha256:9185a7501359f14cb6e4c1c77e6622e61c72206735b1503b86bc0bd13f12a8d8, 합성 개발 자료 SHA 509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53, qwen2.5:3b digest 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b, prompt SHA 1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8, corpus 지문 2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608 고정이다. seed 42·temperature 0·기본 전체 문의 top 3·stream:false·120초 read 제한·loopback Ollama/샌드박스를 유지했다. 2026-12-21 12:43:59–12:56:31 UTC 동안 dev-017→dev-022→dev-024를 3회 순차 반복했다. 장치·시각·옵션·안전 원시는 [9개 run](runs/p84-product/)과 [허용 필드 감사](p84-server-boundary-audit.json)에 있다.

## 관측

| 사례 | 반복 | 제품 chat/헤더 | Gin 완료 행 | 게이트 결과 |
|---|---:|---|---|---|
| dev-017 | 3/3 | read timeout, 헤더 미관측 | 3/3 HTTP 500 핸들러 종료, 처리 시간 각 약 120초 | MODEL_TIMEOUT HOLD 3/3 |
| dev-022 | 3/3 | 응답·헤더 관측 | 3/3 HTTP 200, 처리 시간 3.56–3.91초 | SCHEMA_INVALID HOLD 3/3 |
| dev-024 | 3/3 | read timeout, 헤더 미관측 | 3/3 HTTP 500 핸들러 종료, 처리 시간 각 약 120초 | MODEL_TIMEOUT HOLD 3/3 |

각 단일 사례 실행에서 새 로그 창의 정확한 POST /api/chat 완료 행이 1개였고 제품 실행 시간창과 일치했다(9/9). 이것은 **요청 ID가 없는 조건부 시간 연계**다. Gin 행의 완료 시각과 처리 시간으로 핸들러 시작 시각을 추정할 수 있지만, 응답 시작·첫 바이트·큐/프롬프트 평가/생성 시각은 없다. HTTP 500은 클라이언트 timeout과 비슷한 시각의 **핸들러 종료**이며 모델 응답 완료가 아니다. 다른 클라이언트의 동일 시간창 호출 가능성도 로그 형식만으로 제거할 수 없다. 따라서 내부 병목이나 하나의 timeout 개선 대상을 확정하지 않는다. P8.2에서 dev-022 timeout 3/3이던 결과와 이번 응답 3/3은 서로 다른 실행의 변동이며 성능 추세가 아니다.

모델의 시작 시 캐시/적재 상태와 외부 동시 부하는 별도 계측하지 않았다. 각 run의 장치 표지는 동일하지만 자원 사용량 고정의 증거가 아니며 이번 결과를 자원 병목의 인과 판정으로 사용하지 않는다.

9/9 HOLD, 승인 이벤트 0, 인증·검증 POST 시도 0, 샌드박스 티켓 0이며 각 run의 사례/요약 안전 관계 검산이 통과했다. dev-017의 기대 HOLD도 모델 timeout을 질문 처리 성공으로 바꾸어 세지 않는다.

## 재현·검증·한계

- 실행: python scripts/diagnose_p84_server_boundary.py --run-root evidence/runs/p84-product --output evidence/p84-server-boundary-audit.json
- 합성 로그 반례: python -m pytest -q tests/test_p84_server_boundary.py
- 전체 Python 테스트와 OpenSpec strict는 코드 커밋 2fcb1ab의 [원격 Actions 50803163301](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50803163301) 성공. 실제 Ollama 반복은 로컬에서 실행했으며 CI가 대신하지 않는다.
- 원시 서버 로그는 보존하지 않았으므로 추후 완전히 독립된 재파싱은 불가능하다. 도구는 회전·중복/부재·시간창 불일치 때 연계를 실패로 표시한다. 이번 9건은 조건부 시간 일치만 입증한다.

**A/B/C AI 판정:** A(서버/HTTP)는 동일 시간창의 Gin 종료와 제품 timeout을 구분해 기록했고 요청 ID·첫 바이트 부재로 내부 단계 확정을 기각했다. B(반복/자료)는 동일 코드·모델·자료에서 dev-017/024의 3/3 timeout과 dev-022의 3/3 스키마 HOLD를 별도 분모로 유지했다. C(안전/인수)는 HOLD 9·승인/POST/티켓 0을 확인하고 빠른 HOLD나 로그 500을 품질 성공으로 세지 않았다. 독립 인간 전문가 검토가 아니며 P9의 timeout 후보는 계속 보류한다.
