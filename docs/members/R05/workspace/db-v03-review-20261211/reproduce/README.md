# 재현 안내

1. `python fetch_inputs.py`로 고정 원본 두 파일을 내려받고 SHA-256을 대조합니다.
2. 검증에 사용한 버전은 Python 3.12.7, jsonschema 4.26.0, psycopg 3.3.6, PostgreSQL 14.25입니다.
3. `python verify_static.py`를 실행합니다.
4. 검증 전용의 빈 PostgreSQL 14.25 인스턴스를 루프백 `127.0.0.1:55471`에 구성하고 `review_user`를 준비합니다. 실행기는 시험 데이터베이스 `r05_v02_review`가 이미 있으면 중지합니다.
5. `python verify_postgres.py`, `python verify_semantic.py`, `python verify_index_lock.py` 순서로 실행합니다. 마지막 실행기는 원본과 분리된 합성 테이블을 사용합니다.

원 시험은 WSL Ubuntu에서 `@embedded-postgres/linux-x64@14.25.0-beta.19`로 제공되는 서버 바이너리를 검증 전용 임시 디렉터리에 풀고 실행했습니다. 외부 플랫폼·실제 계정·제품 writer는 사용하지 않았습니다.

`*-results.json`은 실측 결과입니다. `match: true`는 예상과 관측이 일치했다는 뜻으로, 기대한 반례 재현을 포함합니다. 정적 결과의 공통 오류 목록 누락은 본문 F05에 대응합니다.

