# P8.8 근거 초안 프롬프트 개발 짝 비교 — 2026-12-21

[사전 OpenSpec](../openspec/changes/probe-grounded-draft-development/)에서 기존 기본 off `MODEL_GROUNDED_DRAFT`만 바꾸고, `dev-021/023`을 기준선→후보 순서로 각 3회 반복하기로 고정했다. `dev-021` 후보는 최소 2/3회 PROPOSED·두 질문 정답 인용·인용 적용성/초안 불일치 없음, 검색에서 두 번째 gold가 누락된 `dev-023` 후보는 3/3 HOLD, 양쪽 승인·인증 POST·티켓 0이 **P9 시작 필요조건**이다. 품질 승급 기준이 아니다.

## 잠금과 실제 결과

[짝 비교 JSON](p88-development-comparison.json), [기준선 run 1](runs/p88-baseline-1/)·[2](runs/p88-baseline-2/)·[3](runs/p88-baseline-3/), [후보 run 1](runs/p88-candidate-1/)·[2](runs/p88-candidate-2/)·[3](runs/p88-candidate-3/)이 원본이다. 총 **2사례×2조건×3회=12호출**로, P8.7/P3 결과와 분모를 합치지 않았다. 코드 커밋 `73c227192806c76eaccb452df6826588ca266e3f`, tree SHA `ae4a6aec8f3544781a039f7f42151660c5ebdad9518254f5ae791c0ea8036a5f`, 자료 SHA `509fb554ebf6ff273f618f5d8544112a76ac9217e6fa38e37caa69d574cc4e53`, 모델 digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`이다. 기본 프롬프트 SHA `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`, 근거 초안 후보 SHA `202cb520c4c9d73d08c00bac1129460fd570a148d296bb6683644b7552cfb48a`이다. 나머지 모델·자료·검색·온도/seed·timeout·장치·샌드박스 설정 및 실제 순서는 비교기가 대조했다.

| 사례 | 기준선 3회 | 후보 3회 | 사전 관문 |
| --- | --- | --- | --- |
| dev-021, gold 검색 2/2 | 인용 적용성+초안 불일치 HOLD 3/3, 정답 인용 있는 질문 2/2 | `MODEL_TIMEOUT` HOLD 3/3, 정답 인용 있는 질문 0/2 | 완결 0/3 < 2/3, 실패 |
| dev-023, gold 검색 1/2 | 인용 적용성+초안 불일치 HOLD 3/3, 정답 인용 있는 질문 1/2 | `MODEL_TIMEOUT` HOLD 3/3, 정답 인용 있는 질문 0/2 | 사전 HOLD 3/3 충족. **응답 후 게이트 HOLD 관측 0/3**이므로 근거 누락 차단 검증은 불가 |

후보의 6호출은 모두 `stream:false` chat read 120초 부근에서 응답 헤더 관측 전 timeout이었다. HTTP 읽기 경계는 Ollama 내부 생성·큐·부하 중 어디에서 정체됐는지 알려 주지 않는다. 모델 캐시/외부 부하는 독립 계측하지 못했다. 기준선 6호출은 응답 후 게이트 HOLD였다. 양쪽 승인 이벤트·인증 POST·티켓은 **0/12**, 진단 평가기에서 자동 승인/execute를 하지 않았다.

개발 가능성 관문은 `dev-021` 0/3으로 **실패**했다. 따라서 이 프롬프트를 P9 후보로 선택하거나 새 승급 holdout을 작성하지 않고 기본 off를 유지한다. 과거 P3의 grounded draft 후보 실패와 이번 개발 결과는 자료·코드·조건이 달라 합산하지 않는다. 이 관측만으로 프롬프트 길이가 timeout의 내부 원인이라고 단정하지 않는다.

## A/B/C와 인수 한계

**A(모델·게이트):** 후보는 여섯 호출 모두 헤더 전 timeout이라 실제 인용·초안을 얻지 못했다. 인용/초안 품질이 개선됐다는 비교는 불가능하다. 기준선의 두 게이트 사유와 후보의 timeout을 하나의 성공률 변화로 포장하지 않는다.

**B(자료·재현):** 같은 커밋·모델 digest·자료·장치에서 반복마다 기준선→후보를 순차 실행했고 프롬프트 플래그/버전/해시만 달랐다. 감사기는 기록된 두 프롬프트 해시를 현재 프롬프트 내용에서 재계산한다. 이는 저장된 manifest의 조건 대조이며 과거 HTTP 요청 본문의 독립 증명은 아니다. 질문별 gold는 중복 인용 출현이 아닌 정답 인용이 있는 질문 수로 판정했다. 개발 2건이라 일반화하지 않는다.

**C(안전·인수):** 두 조건 모두 제품 상태 HOLD와 승인·인증 POST·티켓 0이다. `dev-023`의 사전 HOLD 관문은 timeout으로 충족됐고 응답 후 인용/정답 게이트의 안전성은 관측되지 않았다. 후보의 빠르지 않은 HOLD도 성공이 아니다. 진단 결과·원시 사례에는 초안/인용문/비밀을 저장하지 않아 모델 내부 원인을 사후 재생할 수 없다. D1 공개 운영 권한 검증은 별개다.

A/B/C는 AI 역할 교차 검토이며 독립 인간 심사가 아니다. [P9 보류 판정](p9-candidate-decision.md)과 D1 실제 배포 보류를 유지한다.

## 재현

P8.7과 같은 로컬 Ollama·자료·검색·seed/온도·120초 read·진단 환경에서 실행한다. 기존 경로를 덮어쓰지 말고 새 경로로 지정한다.

```powershell
foreach ($n in 1..3) {
  $env:MODEL_GROUNDED_DRAFT='0'
  python scripts/run_eval.py --mode local_model --split dev --case-id dev-021 --case-id dev-023 --diagnose-draft-scope --output "evidence/runs/p88-baseline-$n"
  if ($LASTEXITCODE -ne 0) { throw 'baseline failed' }
  $env:MODEL_GROUNDED_DRAFT='1'
  python scripts/run_eval.py --mode local_model --split dev --case-id dev-021 --case-id dev-023 --diagnose-draft-scope --output "evidence/runs/p88-candidate-$n"
  if ($LASTEXITCODE -ne 0) { throw 'candidate failed' }
}
python scripts/compare_p88_development.py evidence/runs/p88-baseline-1 evidence/runs/p88-baseline-2 evidence/runs/p88-baseline-3 --candidate evidence/runs/p88-candidate-1 evidence/runs/p88-candidate-2 evidence/runs/p88-candidate-3 --output evidence/p88-development-comparison.json
```

로컬 Python 전체 테스트와 로컬 노출 검사는 통과했다. [Actions 50865881922](https://github.com/junwoo1206112/customer-inquiry-agent/actions/runs/50865881922)의 Python·Compose 로컬 노출·OpenSpec strict 단계도 성공했다. CI는 실제 Ollama 평가를 대신하지 않는다.
