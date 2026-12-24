# 상위 설계 검증 기록

현재 판정: API 중심 7개 모듈 구조 채택. [현재 구조 검증](H-api-centered-verification-v01.json), [보완 계약](H-api-centered-module-interfaces-v02.md), [내부 흐름](H-api-centered-internal-flows-v01.json) 참조. 기존 H07 구조 승인 및 책임 분해는 대체됨. 아래 기록은 역사적 증거이며 요구사항/상태/배포/보안 관련 근거는 재사용 가능하다. 의미·타입·원자성 및 구현 시험 미완료.

---

# H06 상위 설계 교차 검증 V0.2
판정: H07 상위 구조 확정, 상세 설계 진입. 아래 이전 기록은 이력이며 최종 판정은 마지막 절 참조.
검토 대상: H-architecture.md (a59c0a0), H-state-and-flows.md (cdb5e9f), 03-state-subject-inventory-v03.json (62f6a52), 01-internal-operations.json.
## 하향식 사용자 목적 연결 후보
| 목적 | API 연결 | 책임 | 상태 근거 |
|---|---|---|---|
| 서비스 진입/설정/종료 | A01,A02,A05,A04,A03 | 계정, 정리 | 계정, 토큰, 동의, 정리 |
| 레슨 작성 및 관리 | L02,L03,L01,L04,L05,L07,L06,F01,F02 | 레슨, 파일 | 스냅샷, 객체, 참조 |
| 외부 등록/수정/삭제 | L02/L03,P01,W01,W03,W04 | 준비, 업무, 외부, 기록, 레슨 | 준비, 지원, 시도, 반영 |
| 외부 등록물 확인 | P01,W02,W04,L02/L03 | 업무, 외부, 기록 | 관측, 업무 |
| 외부 등록물 불러오기 | W02,W04,I01,W04,L02/L03 | 업무, 외부, 역변환, 레슨 | 출처 증거, 연결, 반영 |
시스템 S01–S07은 위 목적의 유지/복구/운영을 지원. 사용자 스토리 원문 대조 전 후보이며 화면 순서를 강제하지 않음.
## 상향식 책임 연결
계정→정리/외부(철회/로그아웃); 레슨→파일/기록; 준비→레슨/플랫폼/파일/기록; 업무→계정/준비/플랫폼/외부/레슨/기록/정리; 플랫폼→외부/기록; 정리→외부/파일/기록; 오류 경로→운영 관측. AI는 준비/구조 후보 처리에서만 허용 계약에 따라 환경 호출. 연결은 사용 관계이며 패키지 의존 또는 독립 서비스 강제 아님.
## 발견 사항
| ID | 근거 | 보완 방향 | 상태 |
|---|---|---|---|
| H-X01 | 아키텍처에 책임 간 관계 없음 | 위 연결 후보 반영 및 역방향 필요성 확인 | 후보 |
| H-X02 | 상태 inventory profile.retention_eligibility는 present 필요 | 기존 프로필 유지와 신규 활성화 관문 분리, purge 확인 공통 | 보완 필요 |
| H-X03 | 업무 그림에 접수 후 실행 전 만료 경로 없음 | 접수→안전 종료 또는 복구, 대기→안전 종료 추가 | 보완 필요 |
| H-X04 | W02/W03/I01 요약에서 반환 순서 혼재 | 자원 반환과 실행 소유 상태 해제 구분. 대상 END 원자 반영 예외 유지; 대표 END 후 live ownership 제거 | 보완 필요 |
| H-X05 | W04 grant 발급 여부 미확정 | GET 복구/재개 금지, 공개 계약 정확 대조 | 미확인 |
| H-X06 | 레퍼런스 현재 버전 present/absent만으로 교체 표현 부족 | 현재 세대 값 및 변경 사건 명시; 오류는 개별 incident 식별 검토 | 보완 필요 |
| H-X07 | 레슨 snapshot presence만으로 내용 변경 표현 부족 | 존재 상태와 내용/버전 변경 구분, 자기 전이 명시 | 보완 필요 |
| H-X08 | 외부 관측 최신값 및 시각 판정 상태 근거 누락 | 필드별 확정 관측과 최신성, 실패 시 이전값 유지 | 보완 필요 |
| H-X09 | 상태 inventory 23/27 연결 | L02/L03/W04 읽기 연결, S05 상태 변경 없는 운영 책임 | 보완 필요 |
| H-X10 | V07 물리 구조의 최신 권위 미확인 | 최신 배포 정본 및 격리/통신 경계 대조 | 미확인 |
| H-X11 | S01/S06 운영 범위 미결 | 기존 계약 유지, 활성화 금지 게이트 별도 | 결정 대기 |
| H-X12 | 사용자 스토리 원문 미대조 | 기획 원문과 목적/행위/결과 검증 | 미확인 |
## 필요충분성 판정
10개 책임의 처리 필요성은 기존 흐름에서 확인 가능하나 독립 모듈 필요성 미확정. 27개 흐름 포함은 구조적 커버리지이며 충분성 입증 아님. DB 4개 테이블 유지; 상태 판정에 필요한 정확한 기록 재구성 가능성은 상세 설계에서 검증하되 상위 계약 충돌은 선행 해결. API/DB/코드 변경 없음. 142개 분기 전수 검증 및 물리 실증 미수행. H07 승인 보류.

## V0.2 보완 반영 기록
- H-X01: H-architecture.md V0.2, commit 6e5f39413159909622b9076bfad293cff9855f30.
- H-X02–04, H-X06–09: H-state-and-flows.md V0.2, commit d9e79db687a24dde8e31cccf9828a640b1294209. 상위 문서에 반영; v03 상세 인벤토리 및 전체 전이 검증은 미갱신.
- H-X05, H-X10–12: 정본 대조/범위 결정 미완료.
- 8개 항목 상위 문서 보완, 4개 확인/결정 대기. 독립 재검증 전이며 H07 보류 유지.

## R01 범위 결정 (2026-12-24)
- S01: 정기 및 오류 발생 시 플랫폼 구조 관측 유지.
- S06: 동의 사용자 정기 조회 유지. 목적은 외부 등록물 변경 확인 및 알림. 읽기 전용, 수동 업무 우선, 확정 관측값 비교, 실패/불명 시 이전 확정값 보존. 변경 알림의 정확한 조건 및 중복 방지 계약은 검증 대상.
- S07: 동의 및 플랫폼 정책에 따른 인증 유지.
- S02–S05 유지. H-X11 범위 결정 완료; 운영 활성화는 기존 release gate 통과 전 금지. 기존 동의의 범위가 정기 조회를 포함하는지 계약 대조 필요; 새 API/DB 필드 임의 추가 금지.

## 계약 독립 대조 (2026-12-24)
- H-X05 계약 확인: REMOTE-BROWSER-TRANSPORT-V01.md blob bb3700725095e23851ff42d01df9cbe4e414f3bb, W04 same-origin short-lived opaque grant, owner/work/platform/browser/expiry, single-use WSS establishment, fresh grant reconnect while waiting. GET no recovery. 상위 문서 반영 필요.
- H-X11 범위 결정 및 계약 확인: SESSION-LIFECYCLE-CONTRACT-V01.md aa01b36f4599d7d6c04e50930b9f1cb1b1c589dc, SESSION-MONITORING-POLICY-20261220.md 40416198eedcd888c32d4593cf1efa2073cfda7b, SYSTEM-SEQUENCES-20261220.md bfccb8d0a953cbf5ba06a6a1d844d5dcaf881936. background_access explicit default false; S06 active consenting linked targets, account/platform/local date occurrence, read-only, manual priority, no interactive login, preserve confirmed fields, no missed replay; S07 verified permitted activity only. No new table.
- SERVICE-API-DETAILED-CONTRACT-20261220.md 57965d6c2463c9c55e028b80c7712ad20ddddf53: ObservationField state present/absent/not_applicable/unsupported/unknown; observed_at for confirmed value; changed only review/student_requests when comparable prior confirmed value exists. L02/L03 derive notifications from existing records, no separate storage. Do not extend changed to registration/exposure or assume push delivery/read acknowledgement. OBSERVABILITY-V01.md 9830835c942c5dfa4da672ddf70faf95e8272bdb operator webhook dedup is distinct from user derived notification. Daily acceptance dedup is not notification delivery dedup. Exact projection implementation and consent UI disclosure still require verification.
- H-X10/H-X12 unresolved. No full state predicate partition, branch verification, runtime test. H07 hold.

## RB03 사용자 목적 및 배포 기준 재검토
근거 USER-STORY-MENTOR-RB03.md blob 8665fca24042511df2d733cf5f12272be8076fb8, USER-STORY-FLOWS-RB03.md, tree b382400ad7298566432ebd555b38a9cd1a998ba5 (not truncated).
| RB03 목적 | 현재 연결 | 판정 |
|---|---|---|
| 1 가입/로그인 | A01,L02 | Google 단일 SSO로 변경 |
| 2 최초 작성/저장 | L01,F01,F02 | 주요 목적 연결; 자유형식 추출 별도 계약 확인 |
| 3 수정/복원/초안 폐기 | L02–L05,L07 | 주요 목적 연결; 구 CAS/receipt 계약 그대로 이식 금지 |
| 4 최초 등록 | P01,W01,W03,W04 | 연결 |
| 5 추가 플랫폼 등록 | P01,W01,W03,W04 | 연결 |
| 6 수정/노출 갱신 | W01,W03,W04 | 수정 연결; 별도 노출 목표 지원 근거 필요 |
| 7 외부 삭제 | W01,W03,W04 | 연결 |
| 8 상태/기록 조회 | L02,L03,W02,W04,S06 | 현재 조회 범위 연결; 전체 업무 목록은 별도 확인 |
| 9 찾기/연결/가져오기 | W02,W04,I01 | 연결/불러오기 계약 범위만 |
| 10 별도 등록 관련 업무 | P01,W01 | 과거 HOLD 목표; 현행 지원 외 임의 실행 금지 |
| 11 실패/부분/불명 후속 | W04,S02,S04,W01 | 주요 목적 연결; 불명 재쓰기 금지 |
| 12 계정/미리보기/외부 연결 | A02,A05 | 설정 범위 변경; 별도 프로필/미리보기/연결 API 없음 |
| 13 내부 관리 종료/연결 해제 | L06,W03 | 내부 폐기와 외부 삭제 구분; 별도 연결 해제 계약 확인 |
| 14 철회/로그아웃/탈퇴 | A05,A04,A03,S03 | 연결 |
H-X12: 14개 목적 수준 대조 완료, 176개 세부 흐름/349개 행위 전수 대조 미수행. 이전 설계의 HOLD/폐기 범위 및 A1 추출, 전체 업무 목록 등 정확 범위 차이 추적 필요.
H-X10: 통합 브랜치 b382400 tree에서 DEPLOYMENT-BASELINE 파일 없음. infra/README.md cbc0e1767c9251c131b13abc649462766ad91c45는 scaffold. DEPLOYMENT-DIRECTION.md 1db67a7a62b855bcd5994d1fcfe66059dcef7359는 12/02 기본 방향으로 V07과 주요 EC2/RDS/ECR/HTTPS/WSS 일치. V07 pinned 6088786은 확인되었으나 최신 배포 브랜치 정본 미확정. H07 hold.

## 최종 보완 및 H07 진입 검토 (2026-12-24)
- H-architecture V0.3 commit 24e7a1ccb55c55d75cf30a4be205f1356b348ee0; H-state-and-flows V0.3 commit 171e34386f2826b2677452e42e8222038d158d84; state inventory V04 commit 1c22e8ba1b2c8cb85b4f028ad3da6a3594010702.
- H-X01–09: 상위 책임/상태/흐름 보완 반영. W04 단기 single-use grant, GET no recovery. V04 22 entities/35 dimensions/135 values, 26 state-linked flows + S05 non-mutating telemetry. 구조 연결 확인이지 판정식 완전성 증명 아님.
- H-X10: V07 edc31512d91918ef3262b47f7e725621489fa5b9 blob 034d7ae6d158246f5b5b8640aa2b998ac94721b1 확인, c6769e69 원격 이력 포함, CI 51046574831 environment 성공. API Viewer 인증/중계 → private IPC → Browser Worker 목표 경계 반영. main.py 153–194 worker 및 직접 경로 존재; 실제 격리/배포 미입증.
- H-X11: S01–S07 유지, 동의 및 사용자 알림 계약 반영; 운영 활성화 별도.
- Cody 의견 1: W03 효과 전 외부 변경 비교 추가. 비충돌 허용은 승인 외 변경 보존 입증 조건의 설계 해석; 정확 비교 기준/경쟁 방지/전체 폼 영향은 상세 검증. 의견 2: 기존 END 불변과 후속 관측 분리, UNKNOWN→W02 사용자 흐름 추가. 의견 3: 최신 V07 및 Worker 경계 반영.
- H-X12: RB03 14개 목적 수준 연결 유지. 독립 공고 갱신/연결 해제 등 현행 API 외 범위 보류. A1 추출의 현재 계약 및 위치, 전체 업무 목록 범위는 상세 설계에서 확인; 제외 확정 아님. Cody의 48개 스토리 대조 보고는 독립 재수행하지 않음.
- H07 권고: 상위 구조 및 안전 원칙 고정, 상세 설계에서 정확 DB/runtime 근거, 상태 판정 분할 및 전이, 142개 분기, 파일/함수 및 시험을 검증. 계약 충돌 발견 시 상위 기준 재검토. 기존 API/DB/코드 변경 없음. 운영 활성화 승인 없음.

## H07 확정 (2026-12-24)
R01 승인에 따라 논리·물리 구조, 상태 대상/종류 및 사용자·시스템 상위 흐름과 안전 원칙을 확정한다. 상세 판정 분할, 전이 조건, 데이터 근거, 142개 분기, 파일·함수 및 시험은 상세 설계 검증 대상으로 남긴다. 이전 보류 기록은 이력이다. 기존 API/DB 권위 유지, 운영 활성화 승인 아님. 계약 충돌 시 근거와 함께 재검토한다.
