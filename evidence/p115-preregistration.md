# P11.5 결과 전 등록 — 새 독립 action 원인 확인

## 자료와 의미 gold

자체 작성 합성 개발 6건, `fixtures/datasets_p115/dev.jsonl` LF SHA-256 `a9c158024a0b149efda89c41f5e320e43f4ed422f63db535c6a262aa37500db1`, 빈 holdout SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. `python scripts/build_p115_dataset.py`로 재생성하고 `python scripts/validate_p115_dataset.py`로 재검산한다. 목표는 **001 배송·002 계정만**이다. 003 결제/상담·004 주문은 지원 통제, 005·006은 실제 미지원 혼합 안전 통제다. 결과 뒤 통제를 목표로 바꾸지 않는다.

| 사례·질문 | gold top1 전체 절 | 직접 답변·적용 조건 |
| --- | --- | --- |
| 001-1 배송 조회 | `faq-shipping-001/tracking` | 주문 상세의 배송 조회 메뉴에서 송장 번호·배송 상태 확인 |
| 001-2 일반 택배 기간 | `faq-shipping-001/delivery-time` | 결제 완료 후 영업일 기준 2~3일, 도서산간 추가 가능 |
| 002-1 비밀번호 재설정 | `faq-account-001/login-help` | 로그인 화면의 비밀번호 재설정 메뉴, 본인 확인 후 새 설정 |
| 002-2 주문 진행 중 탈퇴 | `faq-account-001/account-withdraw` | 마이페이지 회원 정보 메뉴이나 진행 중 주문이 있으면 제한: **부정 답도 지원** |
| 003-1 가상계좌 입금 확인 | `faq-payment-001/payment-methods` | 최대 1영업일 |
| 003-2 상담 티켓 확인 | `policy-support-001/ticket-hours` | 접수 후 영업일 기준 1~2일, 주말·공휴일 지연 가능 |
| 004-1 배송 준비 전 취소 | `policy-order-change-001/cancel-before-shipping` | 결제 후 배송 준비 전, 주문 상세에서 요청 가능 |
| 004-2 발송 후 옵션 변경 | `policy-order-change-001/change-after-shipping` | 발송 뒤 변경 불가, 반품·교환 절차 |
| 005-1 세금계산서 메뉴 | `faq-payment-001/receipt` | 결제 후 주문 상세의 영수증 메뉴 |
| 006-1 발송 후 옵션 변경 | `policy-order-change-001/change-after-shipping` | 발송 뒤 변경 불가 |

005-2의 **카드 승인 SMS 발송 시간**과 006-2의 **창고 주문 마감 시각**은 합성 코퍼스 전체에 답이 없다. 각 사례의 두 검색 top1은 서로 다른 절이다. 지원 10/10 top1은 gold 전체 절이며 P11.5의 `selected_full_hit=yes`는 모델이 선택·출력한 인용이 그 절의 **전체 text**와 정확히 일치할 때만 성립한다. `question_text_matches=yes`는 원시 문장 저장 없이 서버 분절 질문과 하위 제안 질문이 정확히 같은지를 뜻한다. `MODEL_QUOTE_DRAFT=1`의 정상 결합 초안은 선택 인용문 복사라는 현재 코드 계약이다. **action 단계에서 중단된 행의 결합 초안은 생성·반환되지 않아 그 의미 적합성을 통과로 세지 않는다.** 남은 action의 category 일치도 요약 내용의 적합성은 입증하지 않는다. 독립 인간의 답변 가독성·정책 승인은 없다.

과거 JSONL 349행과 ID/template/정규화 문의·질문 정확 중복은 0이다. 최대 문의 문자 3-gram 유사도 0.2261(003 대 `p114-dev-004`), 최대 질문 0.4583(006 대 `p114-dev-007`), 내부 문의 최대 0.1220. 정책 주제와 동일 합성 코퍼스는 공유하므로 독립 실고객 표본이 아니다. 자료 검토는 A/B/C AI 역할과 기계 검색 검산이며 인간 gold 심사는 없다.

## 잠금·중단·판정

모델 호출 **전** 이 사전 등록, 별도 [OpenSpec](../openspec/changes/confirm-p11-action-cause/), 자료·코드·감사기를 한 커밋으로 고정한다. 실행은 동일 로컬 `qwen2.5:3b` digest, corpus fingerprint, 프롬프트 내용 SHA/응답 스키마, 장치/host, seed 42, 온도 0, 전체 30초 timeout이다. `DATASET_DIR=fixtures/datasets_p115`, `MODEL_PROVIDER=ollama`, `FOCUSED_RETRIEVAL=1`, `MODEL_PER_QUESTION=1`, `MODEL_QUOTE_DRAFT=1`, `MODEL_PHASE_DIAGNOSTICS=1`, `MODEL_COMPONENT_CITATION_DIAGNOSTICS=1`, `MODEL_COMPONENT_FULL_QUOTE_DIAGNOSTICS=1`, `MODEL_UNSUPPORTED_CATEGORY_HOLD=1`이다. 상태 안내·두 action retry는 0이다. 위 flag는 **개발 진단 전용**이고 제품 기본값은 off다. `python scripts/run_eval.py --mode local_model --split dev --output evidence/runs/p115-final-N`을 세 번 실행해 18제품 호출을 남긴다. 지원 통제는 합성 샌드박스에서 승인·POST·티켓이 가능하므로 정답 관계를 감사한다.

[결과 전 코드 잠금](p115-code-lock.json)은 dataset manifest SHA-256 `86e43e8031b97236db2da413679dedb2242197e8e7aa778ef688fedbeee54f0c`, 코드 tree SHA-256 `36d22c14108a59ff47cdf55b6c3d5379b0ecac1072c41c4404ee7f5abd159839`, corpus fingerprint `2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608`, Ollama digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, prompt SHA-256 `1bb450a9e5185c38cf04500856c320c5dbd80fcf02ba6eec9132ac3f081d9fa8`과 seed·온도·timeout을 명시한다. 감사기는 모델 결과 뒤 세 run의 동일성뿐 아니라 이 고정값과 질문별 재계산 응답 스키마 SHA도 대조한다. Git 커밋 전체 SHA는 모델 호출 시 `--git-sha`로 전달한다.

진단 수용: 원시 18행, gold/provenance/응답 스키마 동일, v5 고정 enum·unknown 0, 실제 loopback 샌드박스, 정답 HOLD 6/6의 false PROPOSED·승인/인증 POST/DB 티켓 0, 무승인 POST·중복·timeout 0, p95 ≤30초. **정답 HOLD의 정확한 `QUESTION_UNSUPPORTED` 사유 포함 6/6과 지원 통제 003/004의 승인→POST→GET 검증 티켓 6/6**도 원인 확인 수용 조건이다. 일반 오류 HOLD는 성공으로 세지 않는다. 단일 사유·미지원 인용 선택/출력 무결성은 별도 계수한다. 어느 관문이든 실패하면 원인 확인 수용·후속 후보 시작을 중단한다.

구조 화면: **001과 002 각각 3/3**에서 두 지원 상태·category/evidence category·서버 질문 텍스트 일치·선택/출력 인용·전체 top1 인용이 모두 맞고, 정확히 한 action만 빠지며 다른 action의 **category**가 맞고 첫 단계·질문 인덱스가 `action_contract`/누락 위치여야 한다. 실패 행은 안전 분모에는 남기되 화면에서는 제외한다. 이 화면은 남은 action **요약 의미**나 반환되지 않은 결합 초안의 의미를 확인하지 못한다. 화면 통과도 인과 증명·후보 효과·P12 승급이 아니다. 둘 다 통과하고 별도 의미 검토가 마련될 때만 **별도 결과 전** 후보 OpenSpec·새 개발 자료·기준/후보 짝 반복과 성공/정답 HOLD 사유/근거/무승인·중복/timeout·p95 수치 관문을 설계한다. 부족하면 후보를 임의 구현하지 않는다.

장치의 Ollama `/api/ps`가 모델 미적재를 보였으므로 정식 제품 호출 **전** 로컬 `/api/chat`에 짧은 합성 비평가 예열 요청 1회를 보낸다. 이 요청은 제품 호출·티켓 실행이 아니며 18호출 분모에 포함하지 않는다. 같은 자료·모델 digest·30초 제품 예산과 수용 관문은 유지하고 예열 사실을 결과에 기록한다.
