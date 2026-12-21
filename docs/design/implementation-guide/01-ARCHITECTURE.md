# 시스템 아키텍처

찾아YOU는 강사의 레슨 정보를 관리하고, 플랫폼별 입력으로 변환하여 승인된 외부 작업을 수행하고 결과를 확인하는 서비스다. 이 문서는 **서비스 경계 → 논리 구조 → 실행 환경 → 권한 및 자원 경계** 순서로 설명한다.

## 1. 서비스 경계

```mermaid
flowchart LR
 U["레슨 강사"] <-->|"요청 / 결과 / 직접 로그인"| S["찾아YOU"]
 S <-->|"인증 증거 검증"| G["Google"]
 S <-->|"제한된 입력 / 후보"| AI["AI Provider"]
 S <-->|"허용된 조회 / 승인된 변경"| P["외부 레슨 플랫폼"]
 S -->|"운영 사건"| O["운영자"]
```

강사는 레슨과 작업 목표를 관리하고 외부 변경을 승인한다. 서비스는 외부 계정의 비밀번호를 수집하지 않고 원격 브라우저에서 직접 로그인을 지원한다. AI는 판단 후보를 반환할 뿐 실행 권한을 갖지 않는다.

## 2. 논리 아키텍처

```mermaid
flowchart TB
 UI["Web UI"] --> API["공개 API / 요청 제어"]
 subgraph CORE["Application core"]
 ID["identity<br/>인증·소유권"]
 L["lesson<br/>레슨·자료"]
 R["reference<br/>플랫폼 규격"]
 P["preparation<br/>변환·승인"]
 W["work_control<br/>수락·실행 제어"]
 A["external_access<br/>외부 접근 판정"]
 E["external_execution<br/>외부 작업"]
 V["verification<br/>결과 판정"]
 O["operations<br/>업무 증거"]
 N["incident<br/>운영 알림"]
 end
 API --> ID
 API --> L
 API --> R
 API --> P
 API --> W
 API --> O
 P --> L
 P --> R
 W --> A
 W --> E
 W --> V
 W --> O
 W --> N
 E --> R
 E --> V
 V -->|"확인된 효과를 반영하도록 인계"| L
 R -->|"필요 시 후보 요청"| AI["AI runtime"]
 P --> AI
 E -->|"예외 후보 요청 경로"| AI
 A --> B["격리 원격 브라우저"]
 E --> B
 R --> RO["허용된 Reference 관측"]
 ID --> DB[("PostgreSQL")]
 L --> DB
 R --> DB
 O --> DB
 L --> FS[("Private S3")]
```

화살표는 대표 업무의 논리적 정보·제어 관계를 나타낸다. 모든 직접 함수 호출을 의미하지 않으며 실제 호출 계약은 모듈 인터페이스 문서가 정한다. 특히 검증 결과의 저장은 레슨 모듈의 권한을 통해 수행한다.

### 대표 업무: 외부 등록·수정

```mermaid
flowchart LR
 L["확정 latest"] --> P["변환·검토"]
 R["Reference"] --> P
 P --> U{"사용자 승인"}
 U -->|승인| W["durable 접수"]
 U -->|미승인| H["외부 효과 없음"]
 W --> E["접근 확인·실행"]
 E --> V["독립 관측·판정"]
 V --> O["증거 기록"]
 V -->|확인된 효과| A["applied 반영"]
 V -->|효과 불명| X["관측 기반 복구<br/>쓰기 재전송 금지"]
```

## 3. 물리 실행 구조

```mermaid
flowchart TB
 subgraph CLIENT["사용자 환경"]
 UI["SPA / 브라우저"]
 end
 subgraph SERVER["서버 환경"]
 API["FastAPI / Uvicorn<br/>모듈러 모놀리스"]
 AI["In-process AI SDK"]
 REPO["In-process repository"]
 B["격리 Playwright + Browser"]
 RO["Reference 관측 실행"]
 T["Scheduler capability"]
 M["Prometheus / Grafana"]
 API --> AI
 API --> REPO
 API --> B
 API --> RO
 T --> API
 M -.->|"private scrape"| API
 M -.-> B
 end
 UI <-->|HTTPS| API
 UI <-->|"HTTPS viewer / WSS 화면·입력"| B
 REPO --> DB[("PostgreSQL")]
 API --> S3[("Private S3")]
 UI <-->|"제한된 signed upload / read"| S3
 B -->|"허용된 외부 작업"| P["외부 플랫폼"]
 RO -->|"허용된 관측"| P
 AI --> MP["AI Provider"]
 API --> G["Google"]
```

viewer 연결은 서비스의 same-origin 인증·grant 검증을 통과한다. 그림은 논리적인 전송 경로이며 별도 공개 브라우저 서버를 요구하지 않는다.

| 구성 | 채택 기준 |
|---|---|
| 프론트엔드 | SPA / 정적 호스팅, CDN 선택 |
| 애플리케이션 | FastAPI, Uvicorn, asyncio, Pydantic |
| 데이터 | PostgreSQL, psycopg pool, in-process repository |
| 외부 실행 | 서버 측 사용자·작업별 격리 Playwright |
| AI | 초기 in-process SDK, 제한 호출 |
| 파일 | Private S3, 저장소 adapter, 별도 업무 DB 테이블 없음 |
| 운영 | 구조화 로그, private Prometheus/Grafana |
| 작업 전달 | durable 접수 후 서버 작업 제어, 기본 broker 없음 |

Celery, Redis, RabbitMQ, 로컬 실행기 및 별도 adapter 서비스는 현행 필수 구성에 포함되지 않는다.

## 4. 권한과 데이터 경계

| 경계 | 허용 | 제한 |
|---|---|---|
| identity | 계정·자체 세션 및 소유권 검증 | 외부 로그인 자격 증명 수집 금지 |
| lesson | lessons 및 파일 권한·수명 관리 | 다른 저장본 링크 보호 |
| reference | 검증된 새 Reference 세대 저장 | AI 직접 저장 금지 |
| preparation | 변환·승인 범위 고정 | 외부 쓰기 금지 |
| external_access / execution | 허용된 브라우저 접근·작업 | 직접 업무 DB 쓰기 금지 |
| verification | 관측 및 효과 판정 | 외부 쓰기 금지 |
| work_control | 수락·수명·복구 제어 | 직접 도메인 DB 쓰기 금지 |
| operations | append-only 업무 증거 | 원문 비밀·브라우저 자료 금지 |
| incident | 안전한 운영 알림 | 업무 결과 변경 권한 없음 |

### 원격 브라우저 수명

```mermaid
flowchart TD
 A["작업별 격리 자원 할당"] --> B{"외부 인증 필요?"}
 B -->|필요| C["사용자 직접 로그인<br/>scoped viewer"]
 C --> D["viewer 입력 회수 / D8 재관측"]
 B -->|불필요| D
 D --> E["허용된 실행 및 관측"]
 E --> F["프로세스·viewer 반환"]
 F --> G{"별도 동의 및 보존 조건 충족?"}
 G -->|예| H["암호화 격리 profile만 보존"]
 G -->|아니오| I["임시 profile 폐기"]
 H -->|"철회·탈퇴·보존 만료"| I
```

background_access 기본 false. 보존 profile과 무인 접근은 release gate 충족 전 비활성이다. S01 Reference 관측은 사용자 자격 증명과 분리한다. S06 연결 목록 관측과 S07 세션 유지는 현행 논리 계약에 포함되지만 운영 활성화 승인은 아니다.

## 5. 자원 제어 및 검증 상태

- API: 제한된 동시 요청, 일반 CRUD 및 상태 조회 용량 확보.
- DB: 짧은 트랜잭션, 외부 I/O 중 트랜잭션 유지 금지.
- AI: 계정별·전체 용량과 토큰 예산, deadline, 직접 도구 금지.
- Browser: 계정·플랫폼·대상 충돌 제어 및 독점 자원 사용.
- 작업: durable 접수 전 용량 및 전달 가능성 확인, 불명 외부 효과 재전송 금지.
- 측정: 도착률, 평균 및 p95 처리시간, 대기시간, 브라우저 메모리, AI 토큰, DB pool 포화. 수치 한도는 실측 전 미확정.

원격 브라우저 격리·재연결, durable dispatch 및 복구, PostgreSQL, S3, 실제 플랫폼 CRUD, 부하 검증은 별도 수행해야 한다. 이 문서는 논리 설계 조회용이다.

## 6. 상세 설계로 이동

- [DB 설계](02-DATABASE.md) · [API 명세](03-API.md) · [모듈 인터페이스](04-MODULE-INTERFACES.md)
- [시스템 흐름](05-SYSTEM-SEQUENCES.md) · [AI 런타임](06-AI-RUNTIME.md) · [검증](07-VERIFICATION.md)

## 7. 적용 원본

[현행 기준 원장](../api/IMPLEMENTATION-BASELINE.json)이 우선한다. [OpenAPI 17.5](../api/openapi-v17.5.json), [FILE-01](../api/FILE-TRANSFER-CONTRACT-V01.md), [수정 DDL](../api/db-v12-schema-corrected.sql)이 해당 범위를 보완한다.

- [IMPLEMENTATION-RUNTIME-ARCHITECTURE-V03.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/IMPLEMENTATION-RUNTIME-ARCHITECTURE-V03.json)
- [MODULE-INTERFACES-V04.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/MODULE-INTERFACES-V04.json)
- [REMOTE-BROWSER-TRANSPORT-V01.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/REMOTE-BROWSER-TRANSPORT-V01.md)
- [SESSION-LIFECYCLE-CONTRACT-V01.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/SESSION-LIFECYCLE-CONTRACT-V01.md)
- [SYSTEM-SEQUENCES-20261220.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/SYSTEM-SEQUENCES-20261220.md)
- [OBSERVABILITY-V01.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/OBSERVABILITY-V01.md)

기존 아키텍처 원본의 NF 기능 목록은 상세 추적용으로 원본에서 조회한다. 과거 Q 번호, 로컬 실행기, S06 제외 문구는 현행 계약으로 사용하지 않는다.
