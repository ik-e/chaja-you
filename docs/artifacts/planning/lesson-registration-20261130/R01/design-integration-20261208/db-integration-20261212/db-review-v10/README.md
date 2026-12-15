# V10 통합 DB 검토 후보 — 2026-12-16

V09 f96e7946c6900d6337f4d6d74b422c76a22bd675 기준. main 및 V09/기존 역사 보존. 4개 테이블·32개 컬럼(계정 6 / 레슨 10 / 플랫폼 8 / 로그 8). accounts.settings 및 StoredSettings/valid_settings 제거. 외부 인증은 작업 중에만 임시 사용하고 종료 시 폐기하며 영속 설정/인증 보관 없음. 기존 데이터 삭제·마이그레이션 및 배포 없음.

lessons V09 내용·JSON 정의 유지. reference V06.1 actions 통합, 6개 후보 보존, 변환 규칙 185개 및 28개 locator 연결 유지, 기존 12개 중복 mapping 제거 근거 확인. 운영 기록은 API 설계 이후 상세 확정; 기존 operations SQL/필드와 V17 참조는 잠정 보존(설계 확정·실행 승인 아님). 실제 API, writer, DB 실행, 접근/효과/결과 관측과 중첩 반복 입력 보완, 탈잉 구조화, 전체 원천 대조와 독립 검증은 OPEN. 기존 B01~B06/L13을 닫지 않음.

DDL은 fresh-schema 검토용이며 JSONB top-level 배열/페이지 shape만 부분 가드; 전체 JSON Schema 및 의미 검증은 별도 필요. 

- design.json: 물리 설계 및 상태
- schema.sql: 검토용 fresh DDL
- json-values.schema.json: V09 Lesson 정의 + V06.1 reference; StoredSettings 없음
- conversion-rules.json: 기존 규칙의 참조 경로만 재연결
- ../reference-v05-six-platform-review/v06.1-actions-minimal/validation.json: 정적 검사 결과 및 한계
