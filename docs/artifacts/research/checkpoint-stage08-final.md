# 독립 DB 검증 최종 체크포인트 — 8단계 보고서 완료 / 실제 DB·서비스 검증 차단

- 갱신: 2026-12-11 KST
- 최종 보고서: `08-independent-db-validation-report.md`
- 입력: `independent-db-validation-stage07-revalidated(1).zip` 162개 파일; 이전 체크포인트는 `prior-stage8/checkpoint.md`에 바이트 동일 보존. 01~07 보고서 및 원래 증거·테스트 원문 보존.
- 통합 검증 기록: `evidence/stage08/integration-verification.json`, `evidence/stage08/finding-register.tsv`, `README-stage08.md`.

## 고정 원본

- V03: commit `a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f`, blob `962961f61b1cfb3abf01ae379d5541e1d963572a`, SHA-256 `c8814c8a2a124e06efe07b0a0003f976b68fb8a6bae1b65e5ce6dbba2e730be1`. 기존 커넥터 원문 검증 기록 보존. 전체 로컬 raw 없음(BLK-01); 8단계 신규 원문 조회 미실행.
- V02: commit `98c3bb826e03b1f5cadf974bdab3211657a90350`, blob `faf3c06e689c7e87f20229687091480acf43b908`, SHA-256 `09066dd0c35882d56d60a5d114c818caa9681148cb125888aef0f8f0f569832e`, 6828 bytes. 8단계 로컬 raw hash/blob 독립 대조 일치.

| 단계 | 상태 |
|---|---|
| 1 | 고정 ref/hash 확인, 전체 V03 raw 로컬 미확보(BLK-01) |
| 2 | 정적 검토·대표 schema 완료, 전체 END envelope/Writer 미검증 |
| 3 | V02 정적 전수 검토 완료, PG 실행 미검증 |
| 4 | 양방향 정적 매핑 완료, 버전 차이 분리, 실제 구현 미확인 |
| 5 | 기존 233개 SQL 실행 계획 차단, 실제 PG14 0 |
| 6 | 구조/스키마/참조 모델 완료(168/88/49 기대 일치), 실제 앱/DB 미검증 |
| 7 | 정적 9/schema 21/model 50 기대 일치, 신규 PG 계획 17 차단, 실제 앱/Worker/DB 미검증 |
| 8 | 최종 보고서/집계/증거 연결 완료. 실제 실행 차단·미확인을 완료로 변경하지 않음 |

## 최종 발견 사항 및 실행 상태

- 26개 추적 그룹: 확인된 정적 결함 2(D-01/D-02), 문서 오류 1(D-03), 설계 누락 5(O-01~05), 버전 차이/위험 2(V-01~02), 잠재 위험 12, 별도 구현/정책 미확인 4. 26개 실제 결함이 아님. DB-204/206은 O-04 동일 근본 원인. DB-701/O-05는 최초 승인과 G17 권한 사용 경계로 O-02와 구별. 8단계 새 결함 ID 없음.
- 실제 PG14/실제 앱 실행 0. 기존 233 + 신규 17 = 250 SQL 계획 모두 미실행/차단; SQLSTATE/EXPLAIN 없음. 기대값 일치율은 제품 합격률이 아님.
- 8단계는 ZIP CRC, 기존 manifest 160/160, 별도 첨부 동일성, V02 raw hash/blob 및 기록 집계만 재확인. 1~7단계 실제 테스트를 새로 수행하지 않음.

## 잔여 및 다음 조치

1. BLK-01 지정 원본 확보 및 전체 schema/END 검증.
2. BLK-02 PG14 격리 환경 확보 후 250개 계획 실행·SQLSTATE 및 실제 catalog/lock/EXPLAIN/restore 수집.
3. V03 대응 DDL/정확 앱·Trusted Writer·Worker·storage·registry 확보, P0/P1 실제 통합 재현 및 핵심 계약 보완.
4. H04 정책/보존/파기 및 REAL, 기타 HOLD 유지. 플랫폼 사실·실제 등록 실행 제외.
5. 수정본 버전과 증거를 구분하여 후속 재검증. 현재 최종 판정: 구현·배포 적합성 승인 보류.

원본 설계/DDL/저장소/운영 DB 변경, 외부 플랫폼 실행 없음.
