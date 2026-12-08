# chaja-you 로컬 통합 검증 핸드오프 (2026-12-08)

## 기준 및 범위
- repo: https://github.com/ik-e/chaja-you
- 독립 재설계 브랜치: r01/db-redesign-20261206
- 기준 커밋: 7e7a57a3066c9ed149c8db5ee79a21172eb4ae68
- main 확인값: 0e3439b453241360a8516194bb6888f1f00f8054
- 설계 경로: docs/artifacts/planning/lesson-registration-20261130/R01/db-redesign-20261206/
- 기준: db29-review-schema-v07.json, db29-integrated-schema-v04.sql, external-auth-execution-policy-v01.json (D13), operation-record-progress-policy-v01.json (D19), db29-auth-store-reference-v01.json, db29-auth-browser-integration-v01.json.
- 목적: 실제 Windows/PG14/Chromium에서 현재 후보 검증. 기존 제품 DB/코드, main, 팀 공통 기준, 실제 외부 플랫폼/클라우드 환경을 변경하지 않는다. 별도 작업 디렉터리 및 테스트 DB 사용. 실제 인증 정보나 외부 변경은 별도 승인 전 금지.

## 패키지
- auth_browser_review/: 기존 최신 참조 검증 ZIP의 모든 파일을 원본 그대로 포함. manifest.json의 25개 항목 무결성 확인 완료. 실제 제품이 아님.
- pg_reference/: 기존 작성된 PostgreSQL DDL 및 시험 코드 복사. 실제 PG 미실행. **pg_transaction_probe.py는 v04 당시의 전체-content REQUEST와 합성 raw START를 사용하므로 v07 영속 계약 통합 시험으로 간주하지 않는다.** 원본 보존 후 v07 digest 저장 방식 및 정확한 참조/검증기로 별도 포팅한다. pg_smoke.sql 역시 물리 제약만 검증한다.
- handoff-manifest.json: 본 패키지 파일의 SHA-256 및 크기. 본 파일 제외.

## 시작 순서
1. Git 기준 커밋 및 파일 해시를 확인하고 현재 로컬 하네스와 격리한다. Python/PG/psycopg/Playwright/Chromium/pywin32/cryptography/jsonschema/boto3 버전 및 OS를 기록한다. 기존 프로젝트 핀을 우선 사용하며 차이를 명시한다. PostgreSQL 14, psycopg 3.2.10 기준. 기존 Linux 참조 환경은 README/results.json 참고.
2. auth_browser_review/에서 CHROMIUM_PATH를 실제 Windows 브라우저 실행 파일로 설정한 뒤 `python -m unittest -v test_runtime`, `python -m unittest -v test_auth_store test_db_binding`. 기존 46 및 50개 참조 시험 재현. `test_runtime.py`의 기본 경로는 Linux이므로 설정 필수. 합성 인증 정보만 사용. v07 회귀: db29_reference/에서 `python final_probe.py 1` (39개; schema 파일을 다시 쓰므로 복사된 시험 디렉터리에서 실행). 필요 시 integrated_probe.py, recovery_probe.py, lifecycle_probe.py를 각각 1회 독립 실행; 구형 시험은 해당 버전으로 명시.
3. PG14 전용 폐기 가능 DB 이름 db29_test* 사용. pg_reference/pg_transaction_probe.py는 DB29_TEST_DSN 환경변수 필요, 무작위 임시 스키마 생성/삭제. DSN/비밀번호는 로그 금지. 실행 전 스크립트 검토. DDL 및 15개 기존 시험부터 확인하되 v04 예제로 표시. 별도 포팅한 v07 시험으로 4/29, 3본 존재, same-key 동일 receipt/다른 의미 충돌, 소유권, 승인 고정, 수락 순서 및 구본 재전달, 원자 롤백, 중복 END, 실제 잠금과 보호를 검증. DB 잠금 획득 후 별도 조회, 승인된 순서 기준 (네트워크 타임스탬프 순서 가정 금지). PostgreSQL과 JSON Schema 검증기 및 실제 서비스 경계의 책임을 구분.
4. WindowsDPAPI + FileStore 실제 시험 추가: 동일 Windows 사용자 복원, 다른 사용자/권한 없는 접근, 파일 변조, ACL, 원자 교체/재시작, 폐기 확인. AES-GCM 합성 테스트는 DPAPI 통과로 취급하지 않는다. 저장소 결과와 DB END/settings commit 사이 실패 재현, 실제 결과 불명은 사용 금지. 보존과 접근/전달/변경 승인 독립.
5. 격리된 테스트 브라우저/로컬 합성 HTTP 서버에서 합성 로그인 상태 복원, 실제 계정 확인 대역, Context/페이지 분리, 권한 종료, 실제 별도 프로세스 강제 종료 전후 (START 전/후, mock 전송 후 END 전), 자원 생존/정리 확인. 업무 DB와 외부 I/O 원자성 가정 금지. UNKNOWN은 자동 재실행하지 않는다. 재연결 후 과거 승인 차단. 정상 종료는 임시 Context만 정리, 유효 보존본 유지. Context.close는 플랫폼 측 로그아웃/물리적 비밀 삭제 증거가 아니다. 실 브라우저 격리와 OS/프로세스 격리 범위 분리.
6. 통합 시험: 요청→승인→인증 복원→계정 확인→START→모의 효과→END→확인된 반영본 갱신→자원 정리. 두 플랫폼 중 하나 UNKNOWN, 반영 실패와 외부 결과 구분, 첨부자료 보호, 이용 종료 시 마지막 본 보존. 새 컬럼/테이블은 반례와 기존 트랜잭션/순서로 해결 불가 근거 없이는 추가하지 않는다. S3 SDK Stubber만 재현; AWS/KMS/IAM 실제 자원 생성·실계정/실제 사이트 접속은 HOLD.

## 완료와 보고
- 보고서: 기준 커밋, 환경/버전, 명령, 증거 로그 경로 및 SHA-256, 시험별 PASS/FAIL/BLOCKED/NOT_RUN, 실제/합성 구분, 수정 전후와 재현 절차, 재시험 결과. 비밀 및 실제 인증값 포함 금지.
- 문제는 환경/시험 코드/설계/구현으로 분류. 테스트 경로/환경 적응/시험 코드 보완은 독립적으로 진행. 사용자 정책/물리 구조 변경/실제 외부 효과/인프라 사용은 근거와 함께 R01 판단 요청. 원본/실패 기록 보존. 테스트 통과 수치만으로 최종 채택 또는 production-ready를 주장하지 않는다.
- 현재 선행 증거: Linux SQLite/합성 인증 저장소 50개, 실제 Chromium 합성 쿠키 및 DB 연동 46개 x 2 = 92개. 실제 DPAPI/AWS/PG/외부 사이트/OS 프로세스 장애는 미검증. 세 번째 브라우저 반복은 중단되어 미포함. 본 패키징에서 시험 재실행 없음.
