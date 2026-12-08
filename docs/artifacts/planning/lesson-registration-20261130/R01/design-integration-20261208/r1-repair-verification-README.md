# R1 보완 재검증

- 고정 대상: `3a5e5d9525832bb3d0df86faab9e21d19a01f9e0`.
- 구조 13/13, 제한 schema 57/57, 순수 모델 25/25. [상세 결과](r1-repair-verification-v02.json).
- 공식 jsonschema/PG14/제품 실행은 미실행. 원래 [R1 실패 기록](r1-verification-v01.json) 보존. [재현 실행기](r1-repair-verify.py): 공통 Python 3.12, jsonschema 4.25.1, psycopg[binary] 3.2.10. `python r1-repair-verify.py` 또는 `python r1-repair-verify.py --dsn 'postgresql://.../disposable_test_db'`. 별도 임시 스키마를 생성/삭제한다. 운영 DB 금지. 실제 writer/동시성/장애/HTTP/browser 시험 별도.
