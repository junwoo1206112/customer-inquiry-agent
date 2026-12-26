# P11.5 manifest 해시 이식성 보정

결과 전 등록 커밋 `57ade747c315f6b36dbf6e90b9b5366e695814b0`의 `fixtures/datasets_p115/manifest.json`은 Windows 작업 트리에서 CRLF 바이트 SHA-256 `86e43e8031b97236db2da413679dedb2242197e8e7aa778ef688fedbeee54f0c`였다. Git blob은 동일 JSON 내용의 LF 바이트 SHA-256 `6fc541393ae30eca2c8b76c0715113c8184c9d48dfba45f16b1e71273b051574`다. `dev.jsonl`은 `.gitattributes`에 따라 양쪽 모두 SHA-256 `a9c158024a0b149efda89c41f5e320e43f4ed422f63db535c6a262aa37500db1`이다.

`f19eb6d`의 결과 감사 뒤 Linux CI에서도 같은 자료 manifest를 검산하도록 **감사기만** `CRLF→LF` 정규화 후 SHA-256으로 바꾸고, `p115-code-lock.json`의 manifest SHA를 LF 값으로 바꾼다. 자료 JSON의 의미·개발 LF SHA·gold·제품 코드/모델/프롬프트/코퍼스·원시 18호출·수치 및 안전 관문은 바꾸지 않는다. 원래 사전 등록 문서의 Windows 바이트 SHA를 삭제하거나 결과 전 잠금이었다고 소급하지 않는다. 원시 run의 `code_sha`는 결과 전 코드의 값이며 후속 감사기 수정 코드의 값이 아니다.
