# 모듈 간 입출력 계약 V01

기준: H-api-centered-logical-architecture-v01.md 및 OpenAPI V17.5. 논리적 요청/반환 관계이며 함수 시그니처 또는 직접 접근 권한을 확정하지 않는다.

| 연결 | 요청/입력 | 반환/출력 | 근거 흐름 |
|---|---|---|---|
| 라우팅 ↔ 계정 | 인증 쿠키, CSRF, Origin, 요청 범위; A01 Google credential | 검증된 account_id 또는 Error | A01~A05 및 보호 API |
| 라우팅 ↔ 레슨 | account_id, lesson_id, Create / Save / LatestSave | Lesson / LessonSummary[] / lesson_id / null | L01~L07 |
| 라우팅 ↔ 플랫폼 | account_id | Platform[] | P01 |
| 라우팅 ↔ 대행 업무 | account_id, W01/W02/W03/I01 원본 요청 또는 work_id | Preparation / work_id / Work | W01~W04,I01 |
| 라우팅 ↔ 파일 | account_id, size_bytes, media_type, sha256 또는 file_id | F01 upload grant 또는 F02 303 Location | F01,F02 |
| 대행 업무 ↔ 레슨 | account_id, lesson_id; 확인된 반영 또는 역변환 결과 | Content, DB_Materials, DB_Applied, 버전; 저장 결과 | W01,W02,W03,I01,S04 |
| 대행 업무 ↔ 플랫폼 | platform_id, 목적; 검증된 변경 후보와 기준 버전 | DB_PlatformReference, 지원 여부, 버전; 갱신 결과 | W01,W02,W03,I01,S01,S02 |
| 레슨/대행 업무 ↔ 파일 | account_id, 자료 참조, 대상, 검증 메타데이터 | 검증된 객체 식별자, 체크섬, 크기; 확정 결과 | L01,L04,L05,W01,W03,I01 |
| 대행 업무 ↔ 외부 연동 | account_id, 목표, 고정 기준, 승인 입력, 실행 소유권 및 기한 | Observation / ReadResult 또는 외부 효과 증거; 접근 상태 | W02,W03,I01,S01,S02,S04,S07 |
| 계정 ↔ 레슨/대행 업무/외부 연동 | account_id, 폐기/동의 변경/연결 종료 범위 | 차단·폐기 결과, 영속 정리 의무 또는 연결 종료 결과 | A03,A04,A05 |
| 대행 업무 ↔ AI | 허용된 최소 입력, 출력 스키마, 기한 및 예산 | 검증 전 후보, 상태, 사용량 또는 오류 | W01,S01 |
| 계정/레슨/플랫폼/대행 업무 ↔ DB | 소유 범위, 조회 조건 또는 검증된 변경 집합 | 해당 모듈 소유 데이터 및 공통 Operations 기록·commit 결과 | A,L,P,W,I,S |
| 파일 ↔ 저장소 | 정확한 객체 식별자, 조건부 서명/검증/확정/삭제 요청 | 서명 권한, 메타데이터, 처리 결과 | F01,F02,L01,L04,L05,S03 |
| 외부 연동 ↔ 외부 플랫폼 | 제한된 브라우저 명령, 대상, 승인 입력 | 페이지 관측, 효과 확인 증거 | W02,W03,I01 |
| 프론트엔드 ↔ 파일 저장소 | 서명된 HTTPS 업로드·다운로드 | 파일 전송 결과 | F01,F02 |
| 프론트엔드 ↔ 백엔드 Viewer 인증·중계 ↔ 격리 브라우저 | 한정된 세션·업무·플랫폼·기한에 묶인 Viewer grant와 동일 출처 WSS | 인증 상호작용·접근 상태 | W02,W03,W04,I01 |
| 계정 ↔ Google | Google credential 검증에 필요한 공개 키 조회 | 공개 키 및 검증된 identity (계정 모듈에서 검증) | A01 |

## 공통 제약
- Operations는 각 모듈이 자신의 변경·관측·오류 근거를 기록하는 공통 DB 테이블로, 대행 업무 전용이 아니다. 공통 기록 함수는 재사용 가능하지만 경유 모듈을 강제하지 않는다.
- 인증 결과는 서버에서 검증한 account_id와 요청 범위이며 인증 원문을 업무 모듈로 전달하지 않는다. 대상 소유권과 효과 직전 권한은 해당 모듈에서 확인한다.
- W03 공개 요청은 preparation_id 및 targets, I01 공개 요청은 work_id 및 targets. 내부 승인 인덱스 등은 서버에서 도출하며 공개 계약에 추가하지 않는다.
- W02/W03/I01은 영속 수락 후 202 work_id, 최종 결과는 W04 Work. 외부 효과 증거는 내부 반영 결과와 분리한다.
- DB 변경은 기존 트랜잭션 경계를 유지: 수락 REQUEST/RESPONSE/TASK, 확인된 반영과 목표 END, 계정 폐기/동의 변경과 정리 의무. 외부 I/O는 DB 트랜잭션과 분리한다.
- AI는 후보만 반환하며 직접 실행/저장 권한 없음. S06/S07 활성화 제한 유지.
- F01은 서명된 POST 허가이지 업로드 완료가 아니며 F02는 303 Location이다.

## 검증 범위
기존 공개 스키마 참조 15개 중 누락 0개. 내부 증거/실행 소유권/파일 식별자 등은 기존 상세 계약을 참조하는 의미 수준의 입출력이며 필드 타입과 상태 전이 검증은 아직 미완료. API/DDL 변경 없음.
