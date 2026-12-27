# P11.6 연구 종료 — 제품 후보 미확정

## 재현 가능한 판정

```powershell
python scripts/close_p11.py --output evidence/p11-closure.json
python -m pytest tests/test_p11_closure.py -q
python scripts/validate_openspec.py
```

[기계 판정](p11-closure.json)은 P11~P11.5 여섯 공식 감사 JSON의 LF 정규화 SHA-256, 원래 수용 플래그와 안전 검사를 대조한다. 예비·제외 run은 합치지 않는다. 다른 자료의 티켓 비율을 시계열 개선으로 비교하지 않는다. 결론은 `research_complete=true`, `candidate_ready=false`, `p12_ready=false`, `quality_improved=false`다. 이 스크립트는 기존 감사 산출물의 잠금과 판정을 검사하며 원시 모델 호출이나 SQLite/HTTP를 다시 실행하지 않는다. 원시 행 재검산은 각 원래 [P11](p11-local-action-evaluation.md), [P11.1](p111-mixed-failure-diagnosis.md), [P11.2](p112-status-guidance-evaluation.md), [P11.3](p113-category-hold-evaluation.md), [P11.4](p114-component-interactions.md), [P11.5](p115-isolated-action-confirmation.md) 감사 명령을 따른다.

| 질문 | 교차 증거와 결론 |
| --- | --- |
| 한 원인만 고치면 P11이 통과하는가 | P11/P11.1 action 재시도 실제 적격·채택 0, P11.2 상태 안내도 목표 상태 3/9→3/9, P11.3 미지원 category 완화는 정확 사유 6/9로 8/9 관문 미달. P11.4의 세 단독 원인 화면이 모두 실패했고 P11.5의 사전 두 action 목표는 0/3·3/3이다. 단일 원인은 확인되지 않았다. |
| 안전한 HOLD와 정확한 사유는 같은가 | 아니다. P11.5 정답 HOLD의 무실행 6/6과 `QUESTION_UNSUPPORTED` 정확 사유 3/6은 별개다. 일반 오류 HOLD는 품질 성공이 아니다. |
| 기존 개발 반복을 P12 승급에 쓸 수 있는가 | 안 된다. P11의 결과를 보며 새 합성 문안을 설계했고 같은 코퍼스·정책 주제를 공유한다. 3회는 동일 사례 반복이며 독립 정책 범위의 일반화가 아니다. |
| 무엇을 구현해야 하는가 | 다음 **P12.0**에서 합성 데모용 명시적 질문 유형·적용 조건·직접 답하는 문장·미지원 확정 범위를 사람과 확정한 뒤 서버 소유의 제한 근거 계약을 별도 OpenSpec으로 설계한다. 범위 밖은 HOLD이고 기존 모델 경로·게이트·승인·loopback 샌드박스를 우회하지 않는다. 지금은 설계 방향이며 구현·효과를 주장하지 않는다. |

## A/B/C AI 교차 검토

- **A — 제품·모델:** 모델이 상태·범주·인용·초안·action을 한 번에 생성해 첫 결합 오류가 다른 결함을 가린다. 근거 계약을 서버가 소유하는 구조 변경을 권장했다. 검색 문자 점수나 인용 일치만으로 의미적 지원을 판정하지 말라고 지적했다.
- **B — 자료·재현:** 002의 action 누락 3회는 독립 사례 한 건이다. 001의 성공이나 003의 복합 실패를 두 번째 독립 목표로 재명명할 수 없다. 각 감사의 고정 분모를 유지하고 P12에는 새 holdout을 요구했다.
- **C — 안전·인수:** 서버 보정만으로 `PROPOSED`를 늘리면 잘못 지원한 질문의 티켓 위험이 생긴다. HOLD 승인·실행 409, 인증·승인 해시·실행 직전 버전, POST/GET 동일성·멱등·loopback을 유지해야 한다. 원문 없는 기록 주장은 P11 진단 메타데이터에만 한정된다.

세 역할은 AI 읽기 전용 검토이며 독립 인간 전문가나 현업 정책 승인자가 아니다. 실제 정책의 적용 범위, 답변·action 요약의 의미와 가독성, 독립 gold 검토는 미결정이다. 기존 로컬 Ollama 모델과 loopback 샌드박스의 자체 작성 합성 증거만 사용했다. 제품 플래그 기본값은 모두 off, 공개 실행 서버는 없다.

검증: `python -m pytest -q` 전체 통과(실제 Ollama opt-in smoke 1건 skip), 변경 파일 Ruff 통과, `python scripts/check_local_exposure.py` 통과, OpenSpec 구조 검사 통과, 로컬 공식 CLI 2.4.1의 새 변경·원래 변경·후속 변경 strict 검사 통과. 이 검증은 새 실제 모델 품질 평가를 포함하지 않는다.

결과 커밋 `62b634c`의 [원격 Actions 52096775415](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/52096775415)에서도 Python 전체 테스트, Compose 노출 검사, OpenSpec strict가 성공했다. CI는 새 Ollama 품질을 평가하지 않는다.
