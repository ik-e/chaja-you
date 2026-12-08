# R1 상세 설계 검증 — 2026-12-08

Snapshot: `39b2807998cf29313e975aaf6141d78239d6d931` · **R1 NOT PASSED / 구조 검사 완료, 계약 공백 확인, 실제 PG14 미실행**.

- [검증 정본 JSON](r1-verification-v01.json): 257개 실제 분기 ID 및 변경 판정, 40개 실제 API/기존 wire 의존성, 17개 논리 상태, 검증 결과·반례·최소 수정.
- [재현 실행기](r1-verify.py): Python 3.12 + jsonschema 4.25.1 / psycopg[binary] 3.2.10, PG14 disposable DB. 같은 후보 스냅샷 기준. 실행기 자체는 현재 환경에서 실행하지 않았음.

| 검증 | 결과 |
|---|---|
| 구조 검사 | 11/11 |
| 실제 schema 정의 대상 제한 JS 인스턴스 검사 | 32/32 |
| 계약 closure/반례 조건 | 0/6 (F01~06) |
| 분기 분류 | 257개; {"RETAIN_SEMANTICS":183,"AMEND_OR_VERIFY":54,"HOLD":14,"DEFER_IMPLEMENTATION_KEEP_CONTRACT":6} |
| API 분류 | 40개; {"CHANGE":17,"PROJECTION":10,"REPLACE":3,"KEEP":9,"HOLD":1} |
| PG14/제품/브라우저 | NOT_RUN |

**확정된 충돌:** Q19 편집본만 있는 레슨의 DRAFT 제거 → 3본 모두 NULL. 기존 활성 빈 레슨 및 Q19 독립성 계약은 유지해야 하나 DB28 CHECK가 막는다. 기존 구현은 DRAFT만 제거 후 행 유지. 필드 추가 필요 없음. 기존 DDL 보존하고 보완 후보에서 제약 수정.

**구체 공백:** F02 독립 종료 준비 결과/보완 입력/재현 계약, F03 기존 40 route 실제 wire 호환 및 필수 키 전환, F04 15 START variant 및 writer/권한/실행권, F05 서버 인증 보존/복원/철회/비밀 위치 공개 원자성. F06 UPDATE/DELETE 승인형은 현재 MOCK CREATE 우선 경계 밖; 지원 범위 확정 후 구현. F07 외부 계정 cardinality/참조, F08 실제 접수순서·장애·실행 제어 검증.

## 로컬 재현
```sh
# common pinned Python environment; use local authorized harness only
python r1-verify.py
python r1-verify.py --dsn 'postgresql://.../disposable_test_db' --output /tmp/r1-pg14.json
```
테스트 DB에 임시 랜덤 schema를 만들고 종료 시 삭제. 실제 운영 DB/플랫폼/인증 정보 사용 금지. 실행 결과를 위 JSON의 해당 snapshot과 함께 기록. PG01은 현재 DDL에 대한 기대 실패 반례; 실제 수행·동시성·장애 복구는 실제 gateway/worker에서 별도 시험. 원본 설계와 제품 코드는 본 검증에서 수정하지 않는다.

검증 작성자 오기 수정: 최초 검증 커밋의 T03 Q15:U5 참조는 실제 Q15:U4로 정정. 원본 257 ID 집합을 재대조하여 통과. 최초 실패 기록은 JSON review_corrections 및 Git 이력에 보존. 설계 결함 F01~F08의 판정은 변경 없음.
