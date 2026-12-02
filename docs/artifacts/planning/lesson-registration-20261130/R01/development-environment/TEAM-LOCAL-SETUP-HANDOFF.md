# 팀원 개발환경 사전 준비 요청 (R01)
2026-12-02 / **ENV-PREP-20261202 / READY_FOR_TEAM_LOCAL_CHECK**
현재 설계 최종 합의와 병렬로 개발 작업 공간 및 로컬 환경을 준비한다. 기술 스택과 세부 구현 방법은 구현자가 계획한다. 본 요청은 기존 자산의 안전한 참조/재현 및 계획 확인이며 신규 구현 TASK/실제 외부 실행/유료 모델 호출 승인이 아니다.

## 1. 먼저 확인
- [공통 로컬 구축 안내](LOCAL-SETUP.md) / [실제 파일·소유권·의존 지도](DEVELOPER-REFERENCE-MAP.md) / [검증 결과](ENV-PREP-REVIEW-20261202.md).
- 본인 안내: [R01](R01-LOCAL-GUIDE.md), [R02](R02-LOCAL-GUIDE.md), [R03](R03-LOCAL-GUIDE.md), [R04](R04-LOCAL-GUIDE.md), [R05](R05-LOCAL-GUIDE.md).
- 설계 후보 `c17e86a284bee63359a9d93ca31f20847675749c`, 기존 제품 `16b76dc3ca432bae8c6b8a740b9efd4212a5c6b8`, 역할별 legacy ref는 안내서대로 구분. CURRENT 및 실제 TASK/intent를 먼저 확인. 기존 브랜치/개인 변경 보존.

## 2. 팀원별 사전 작업
| 역할 | 확인할 준비 사항 |
|---|---|
| R01 | 공통 reference, 실행/검증 진입점, 경로 소유권·공유 설정, 통합 계획 확인 |
| R02 | preparation/fake extractor/fixture, 데이터 정의·DDL 참고, R03과 DB 경계 및 시험 준비, 가능한 인계 자료 정리 |
| R03 | app ref/API/저장 독립 환경, R02 데이터 계약 및 R04 HTTP, R05 실행 stub/fixture |
| R04 | web/soomgo 개별 경로와 환경, API base/origin/Viewer, 명시 mock 및 네트워크 실패가 성공으로 표시되지 않는 검증 계획 |
| R05 | remote/kmong 독립 ref, 브라우저·합성 사이트·세션 격리·종료; R03/R04의 연결 계약 |
실제 설치/도구/실행 기술은 구현자가 결정. 기존 명령은 legacy 재현에만 사용. 개인 작업 공간에서 의존성 설치 및 mock 독립 시험을 확인할 수 있으나 변경 코드의 구현 착수나 공용 설정 수정은 별도 승인 후 진행.

## 3. 회신 형식 (package별)
```text
역할 / package / 확인한 설계 SHA / 기존 구현 source SHA
OS / 사용 도구·버전:
작업 cwd (repo-relative) / 소유 경로:
install / start / health / test / stop:
port·origin / DB·임시 파일·브라우저 경로 (비민감):
의존 모듈·mock/fixture / 관련 IF:
공통 파일·계약 변경 필요 여부 및 영향 담당자:
실제 결과: PASS | FAIL | NOT_RUN (명령과 범위, 근거)
제약·미확인 사항 / 요청:
신규 구현 계획: 기술 및 내부 구현 방식 (후속 TASK 승인 전 후보)
```
비밀값·개인 절대 경로·실제 인증 정보·브라우저 세션·원본 개인정보를 공개 저장소에 넣지 않는다. 실제 결과를 정리한 본인 별도 기록 또는 회신 링크를 R01에 전달. 응답 없음은 승인/성공 아님. 공유/상호 의존 변경은 영향 담당자 협의, 기존 파일을 직접 무단 수정하지 않는다.

## 4. 다음
R01은 [환경 확인 원장](LOCAL-READINESS.json)에 package별 회신과 실패/미실행 근거를 연결하고 필요한 공통 조정을 검토한다. 최종 설계 및 신규 구현 배정 확정 후 공통 개발 기준선·계약·물리 경로를 동기화하고 실제 clean checkout 및 팀별 독립 환경 검증을 완료한다. 실제 외부/유료 호출은 별도 승인까지 HOLD.

## 5. 개발 운영 범위 보완
[책임·공유 계약·우선순위 규칙](DEV-OPERATING-BOUNDARIES.md) 참조. 새 구현 승인 이후의 작업 분할·재사용·개발/통합 순서·검증 방법·AI 사용은 담당자 자율. 관련 owner끼리 협의하고 해결되지 않으면 R01이 조정한다. 기존 공통 정책·제품 범위 및 공식 릴리스 권한은 유지하며, 모든 변경에 R01 승인 필요라는 의미가 아니다.

통합·배포에 필요한 실행·설정·연결 정보를 기존 PLAN/README에 제공할 때 [ENV-01~03 공통 기준](INTEGRATION-ENVIRONMENT.md)을 참조한다. 실제 AWS 구성은 잠정 권장안이며 별도 제출 문서나 기술 강제 없음.
