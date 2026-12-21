# STEP1 검토본 — 강사 가이드 대조

- [기획서 및 요구사항 명세서](기획서_및_요구사항_명세서.md)
- [WBS](WBS_제출본.md)
- [이전 검토본](../submission-20261221/README.md). 기존 제출본과 이전 검토본은 보존한다.

## 검토 기준

- [기획서 작성 가이드](https://gt.isitsoft.kr/publicproj/aio-01d4-stu/src/branch/main/Lecture/FinalProject/Doc/Step1/%EA%B8%B0%ED%9A%8D%EC%84%9C_%EC%9E%98_%EC%93%B0%EB%8A%94_%EB%B2%95.pdf) pp. 6–18 및 [기획서 샘플](https://gt.isitsoft.kr/publicproj/aio-01d4-stu/src/branch/main/Lecture/FinalProject/Doc/%EC%B5%9C%EC%A2%85%ED%94%84%EB%A1%9C%EC%A0%9D%ED%8A%B8_%EC%A3%BC%EC%9A%94%EC%82%B0%EC%B6%9C%EB%AC%BC_%EA%B8%B0%ED%9A%8D%EC%84%9C_%EC%83%98%ED%94%8C.docx): 샘플의 3개 대목차 안에 문제·사용자·전후 시나리오, 필수 기능과 개별 확인 기준, 구성도·평가·일정·위험을 배치했다. 별도 수익 모델은 STEP1 가이드의 제출 전 점검 항목과 샘플 목차에서 요구하지 않는다.
- [WBS 작성 가이드](https://gt.isitsoft.kr/publicproj/aio-01d4-stu/src/branch/main/Lecture/FinalProject/Doc/Step1/WBS_%EC%9E%98_%EC%93%B0%EB%8A%94_%EB%B2%95.pdf) pp. 13–19 및 [WBS 샘플](https://gt.isitsoft.kr/publicproj/aio-01d4-stu/src/branch/main/Lecture/FinalProject/Doc/%EC%B5%9C%EC%A2%85%ED%94%84%EB%A1%9C%EC%A0%9D%ED%8A%B8_%EC%A3%BC%EC%9A%94%EC%82%B0%EC%B6%9C%EB%AC%BC_WBS_%EC%83%98%ED%94%8C.docx): 샘플의 4개 대목차와 계획·실적 표시를 유지하고, 담당·선행·독립 검토·마감 전 여유를 남은 작업 중심으로 정리했다.
- [구현 기준](../../design/api/IMPLEMENTATION-BASELINE.json)과 [작업 분담](../../design/api/IMPLEMENTATION-WORK-ALLOCATION.md): 구현 계약은 본문에 재정의하지 않았다. 조건부 운영과 실제 외부 실행은 기본 시연 범위와 분리했다.

## 확인 결과 및 남은 실측

- F01–F29 각각에 충족 조건을 적었고, 간트 차트와 작업 계획표의 27개 ID·순서가 일치한다.
- 1/4 내부 검토·근거 확정과 1/5 STEP5 제출, 1/6 최종 발표를 구분했다. 외부 플랫폼 운영 배포 승인을 뜻하지 않는다.
- 기준값·목표 수치의 실측, 미배정 독립 검토자, 과거 일일 기록 전체 대조, 렌더링 및 공식 제출 접수는 미확인이다. 과거 실제 일자·공수는 추정하지 않았다.
- 검토한 문서 blob: 기획서 3584e7ee0455afc22b7ed421979989b75dda62f1, WBS 55a4618ca487e2a5bc4e8189a61a541e1706d23a.

- 후속 검토: 기존 등록물 가져오기, 외부 인증 세션 정책, 직접 인증 흐름 및 사용자 평가 보완. 과거 제출의 선행 관계는 당시 초안과 후속 재설계를 구별했으며 당시 세부 선행 관계는 추가 근거 확인 대상이다. 통합 시험 기준에 격리·장애·복구·성능을 추가했다.
- 재조회 검사: 간트/계획표 27개 ID 순서 및 고유성 일치, F01–F29 개별 행 확인. 렌더링과 과거 일일 기록 전체 대조는 미실시.

- 최종 보완: F03 입력과 변환 범위 구별, 주제 전환·설계 통합·환경 준비·협업 설계 보완 일정 반영. 간트와 계획표 27개 ID 순서 재검증 통과. 실제 렌더링 및 제출 접수 미확인.
