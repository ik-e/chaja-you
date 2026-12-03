# 대시보드 제출물 현행화 계획 — 12월 2일

2026-12-02 · 찾아you 레슨 등록 지원 · R01 검토용. 설계 기준 RB-20261202-03 `d81081486b7f14b277c367d5b1fdac882022b247`, 개발환경 DEV-BASELINE-20261202 `154b5b8d869407e541df402b25cefc9e944319bf`. 고정 기준 지정 및 정책 확정, 공식 전체 validator·직접 계약 합의·실제 제품 수용은 대기. 공식 제출/멘토 확인/구현 완료를 의미하지 않음.

실제 팀 대시보드 1팀 A25:I41을 12/2 읽기 전용 조회. 16개 항목 및 마감·표시 상태 아래 기록. 비공개 Drive 링크·개인 정보는 복제하지 않는다. 기존 제출 링크/상태는 수정하지 않았다. 12/2 최신 강사 원본 f6567fab 스냅샷 확인. 기존 제출본은 이전 설계 기준이므로 실제 제출 상태와 현행화 필요 여부를 구별한다.

| 산출물 | 마감 | 대시보드 표시 | 우선 | 현행화 사항 |
|---|---|---|---|---|
| 기획서(요구사항 명세 포함) | 11-13 | 보완요청 | P0 | V1.2 타깃/Pain/3 핵심 피처·29 기능, 48 story 및 범위·미확인·MVP 상태, 요구사항·수용 기준과 연결. 이전 주제/기획 수치 제거. |
| WBS | 11-13 | 보완요청 | P0 | 기존 수행·설계/개발 전환·7 package 및 12/8·1/4 목표, 실제 완료/보류/남은 공수 구분. owner 일정/가용성 회신 후 확정. |
| API 설계 문서 | 11-20 | 작성중 | P0 | 40 API를 RB03 계약·exchange에서 생성; A15 query/정확 키, 요청·응답·권한·오류·상태·예시; 기존 HTTP와 설계 구분. |
| 데이터베이스 스키마 설계서 | 11-20 | 작성중 | P0 | PostgreSQL 9관계/97컬럼, ERD·PK/FK·제약·필드 의미/범위/예시·3본/생애주기·부하/이관 판단. |
| 단일 에이전트 상태 전이 그래프 설계서 | 11-27 | 작성중 | P0 | 12/2 개정 9절 가이드 반영: PREP 범위, 노드·State·전이·도구·메모리·종료, 코드/설계/시험 구분. 반복·실패 출구, 기존 서비스 전체 상태와 별개. |
| 자기 성찰 로직 테스트 결과서 | 12-04 | 작성중 | P0 | 최신 가이드의 동일 입력 A/B, 기준별 평가/수정/재평가, 로그·종료·반복·토큰·시간, 실제 실행 증빙. 현행 자기 성찰 A/B 0건 보고; 초기 모델 비교와 구분. |
| 멀티 에이전트 협업 아키텍처 설계서 | 12-11 | 작성중 | P1 | 12/2 신규 PPT 작성 가이드 9절; 역할·도구 권한·인계·공유 State·라우팅·실패/폴백 및 협업 시험. 현 11개 컴포넌트를 11 agent라고 오인 금지. |
| AI 보안 가드레일 설계 문서 | 12-18 | 작성중 | P2 | 12/2 신규 가이드, 권한·승인·세션·모델/도구 비신뢰 데이터·실패 경계와 RB03 근거. |
| Auto-Healing 구현 결과서 | 12-18 | 작성중 | P2 | 새 가이드, 안전한 내부 서비스 복구와 불명 외부 효과 구별. 외부 자동 재제출 금지. 장애 주입·감지·복구 시간/율은 실측 후. |
| 대화형 AI 웹 애플리케이션 | 12-24 | 작성중 | P3 | 실제 동일 후보 제품·실행/접근 가능 URL과 사용자 기능 시연. |
| 통합 테스트 결과서 | 12-31 | 미착수 | P3 | main 동일 SHA의 내부 PG/HTTP/UI 및 명시 mock/actual, 실패·복구·사용자 가치 시험. |
| 배포 아키텍처 설계도 | 12-31 | 미착수 | P3 | Docker/VM/AWS 기본은 확정, 실제 구현 리소스·접점과 배포 구조가 생긴 후 상세 설계. |
| 중간 발표 PT 자료 | 12-08 | 미착수 | P0 | 문제·기획·설계·구현 근거·현실적 계획, 핵심 기능 1개 이상 안정 시연; 별도 6칸 준비안과 MVP 진척 분리. |
| 최종 발표 PT 자료 | 01-04 | 미착수 | P3 | 제품 검증·실제 시연·제약·개인 기여. |
| 프로젝트 개발 소스코드 | 01-04 | 작성중 | P3 | 최종 commit, 실행 안내·의존성·비밀 없는 설정 및 시험 근거. |
| 시연영상 | 01-04 | 미착수 | P3 | 실제 동작·버전·연속 흐름, 모의·녹화 구분, 편집/재생 검증. |

## 작업 방식
- P0: 오늘 멘토링 설명 → STEP1/2/3 설계 현행화 → 12/4 자기 성찰 결과(실제 시험 의존) 및 12/8 중간 발표 준비 병행. P1: 12/11 협업 설계 PPT, P2: 12/18 보안/Auto-Healing. P3: 실제 제품/통합/배포/최종 산출물은 구현 이후.
- STEP1 기획·WBS는 실제 보완 요청 사유를 먼저 확인하고 기존 목차·양식을 보존. STEP2 API와 DB는 RB-03 활성 contract/exchange/dictionary/DDL/trace에서 동일 고정 SHA로 재생성·검증하고 이전 구현과 구분. 데이터 의미와 실제 제약/예시를 함께 제시. STEP3은 개정 가이드 형식과 교육 요구를 PREP의 실제 가치에 연결. 단순 에러 재시도를 자기 성찰, 외부 제출 재실행을 Auto-Healing으로 주장하지 않는다.
- 구현 결과가 필요한 결과서는 설계/시험 계획과 실제 run 결과를 분리. 성과·완료·합격률·비용·배포 URL을 추측하지 않는다. 기존 11/26 잠정 제출본은 역사 근거로 보존하고 새로운 제출 프로젝션에서 현행 기준을 적용. 담당자들은 시험/근거만 제공하고 R01이 제출 문서를 종합하는 후보(신규 TASK/일정 배정 아님).
- 공식 목차/양식 대조 → 원본 pin 및 정합성 확인 → 읽을 수 있는 제출 형식 변환/시각 검토 → 열람 권한 확인 → 대시보드 링크 등록 및 제출완료 상태 변경 → 피드백/보완. 제출 전까지 공식 상태를 임의로 바꾸지 않는다. WBS 별도 제출 방식은 최신 안내 확인.

## 최신 공식 가이드
- [산출물 작성 및 제출](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/OUTPUT-GUIDE.md): 제공 목차를 기본으로 작성하고 확인 가능한 형식·권한·대시보드 링크/상태를 갖춘다.
- [STEP3 상태 전이 그래프](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step3/단일에이전트_상태전이그래프_설계서_가이드.html) · [STEP3 자기 성찰 시험](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step3/자기성찰_테스트결과서_가이드.html): 12/2 개정.
- [STEP4 협업 설계 PPT](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step4/STEP4_협업아키텍처설계서_PPT작성가이드.html) · [AI 보안 가드레일](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step4/STEP4_AI보안가드레일설계문서_작성가이드.html) · [Auto-Healing](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step4/STEP4_AutoHealing구현결과서_작성가이드.html): 12/2 신규.
- [중간발표 시연 준비](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step4/중간발표_시연준비문서_가이드.html) · [매니저 공통 가이드](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/MANAGER-GUIDE.md): 시연 준비는 추가 공식 산출물이 아니며, 중간 발표 핵심 기능 한 가지 이상 안정 시연. 발표 시간/배점 추정 없음.
- [기존 16개 산출물 레지스트리](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/deliverables/registry.json) · [기존 제출본 원본 매핑](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/deliverables/lesson-registration-20261125.json) · [고정 설계](https://github.com/ik-e/chaja-you/tree/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design).

다음 산출물은 [오늘 멘토링 설명](MENTORING-DESIGN-BRIEF-20261202.md), [중간 발표 준비](MIDTERM-PREPARATION-20261202.md). 16개 전체를 동시에 완성하거나 제출하는 계획이 아니다. 본 기록은 준비 및 실제 상태 대조이며 기존 공식 제출본 및 대시보드는 그대로.
