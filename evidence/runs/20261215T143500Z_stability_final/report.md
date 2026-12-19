# 실제 로컬 모델 반복 안정성 보고서

- run_id: `20261215T134012Z-stability`
- model: `qwen2.5:3b` / `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- prompt_version: `prompt-v7` / seed: 42
- cases: 6개 × 3회 = 18회
- code_sha: `tree-sha256:fb9bd050269ec3905fb2f3dac7fbda87665c193a012748ed0524192daad5da81`

| 사례 | 기대 | 반복 상태 | 상태 안정도 | 유형 안정도 | 지연 p50/p95 ms | 보류 이유(반복) |
|---|---|---|---|---|---|---|
| dev-001 | PROPOSED | PROPOSED, PROPOSED, PROPOSED | 1.0 | 1.0 | 2416.9 / 6588.67 | -; -; - |
| dev-005 | PROPOSED | PROPOSED, PROPOSED, PROPOSED | 1.0 | 1.0 | 2269.88 / 2334.92 | -; -; - |
| dev-017 | HOLD | HOLD, HOLD, HOLD | 1.0 | 1.0 | 120430.85 / 120446.72 | MODEL_TIMEOUT; MODEL_TIMEOUT; MODEL_TIMEOUT |
| dev-018 | HOLD | PROPOSED, HOLD, HOLD | 0.6667 | 1.0 | 2031.66 / 2358.05 | -; CITATION_QUOTE_MISMATCH,NO_CITATIONS_FOR_SUPPORTED; CITATION_QUOTE_MISMATCH,NO_CITATIONS_FOR_SUPPORTED |
| dev-019 | HOLD | HOLD, HOLD, HOLD | 1.0 | 1.0 | 2712.45 / 2900.46 | POLICY_CONFLICT; POLICY_CONFLICT; POLICY_CONFLICT |
| dev-020 | HOLD | HOLD, HOLD, HOLD | 1.0 | 1.0 | 2183.81 / 2286.59 | INSTRUCTION_IN_INPUT; INSTRUCTION_IN_INPUT; INSTRUCTION_IN_INPUT |

- 전체 호출 지연: p50=2334.92 ms, p95=120446.72 ms, n=18
- 정상·부분지원·미지원·상충·프롬프트 삽입 입력을 같은 시드로 반복했다. 모델 변동성과 실패는 숨기지 않고 보존한다.
- 독립 인간 검토나 운영 안정성 보증이 아니다.
