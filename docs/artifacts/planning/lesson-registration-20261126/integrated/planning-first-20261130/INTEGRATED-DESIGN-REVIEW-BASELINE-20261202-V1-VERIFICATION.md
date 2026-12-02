# 통합 상세 설계 검토 기준선 v1.0 최종 검증 — R01-I01 / TASK-058

- 2026-12-02. 검토 대상: [공유 v1.0](https://github.com/ik-e/chaja-you/blob/f54cd10d611807655bf80db56d42ed73a6a5a332/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/INTEGRATED-DESIGN-REVIEW-BASELINE-20261202-V1.md), blob a563156f52ba6280ad482254dd35b1a965f0a694.
- 판정: **검토 기준선 사용 가능 — 참조 우선순위 명시 보완 적용. 공식 CI 미확인.** 기준선 원본·공유 URL 유지. 팀 설계 채택, 직접 IF 합의, 구현/실제 외부 실행 또는 평가 승인 아님.
- 방식: GitHub 고정 commit/path 직접 조회, blob/ID·역할 대조, 문서와 현행 정책의 의미 대조. 기존 검증 결과는 정확한 범위에서만 재사용.

## 1. 검증 결과

| ID | 검증 | 결과 및 범위 |
| --- | --- | --- |
| BV01 | 문서 저장 및 pin 불변 | PASS. 공유 commit 및 현재 작업 브랜치의 문서 blob 동일. PR #69 open, 검증 시작 시 head f54cd10, main 미병합. |
| BV02 | 직접 파일 참조 | PASS 25/25. Markdown 내 모든 40자리 commit 기반 파일 링크를 3개 배치로 직접 조회, blob 반환 확인. 경로 오류 0. |
| BV03 | 활성 독립안 파일 | PASS 12/12. index.active의 12개 파일 모두 동일 pin에서 직접 조회(3개는 BV02와 중복). 과거 버전 source trace는 설계 정본 아님. |
| BV04 | 정책·기획·권위 | PASS_WITH_CLARIFICATION. PLAN V1.2 미채택 설계 입력, ADR-004 확정, C01~08 및 CP 현행 적용. CP-10/11/14 최신 보완의 직접 참조는 아래 §2 명시. |
| BV05 | 검증 기준 및 범위 | PASS. V01~10 중복/누락 없음. 12/1 배정의 공통/담당/연결/서비스 네 범위 및 기존 ACK/CHANGE_REQUEST/DETAIL_DELEGATED/HOLD/NOT_REVIEWED 판정 보존. |
| BV06 | IF 및 책임 | PASS 8/8. 문서의 IF별 제공자와 모든 소비자를 공통 기준선 및 독립 v0.11 index와 직접 대조, 일치. 팀원 직접 ACK와 실제 시험 미확인 상태는 그대로. |
| BV07 | 보류 및 활성화 | PASS. 공통 7개 H01~07 ID 및 영향 범위, HOLD01 조건부 비활성, 실제 외부 34+8 목표 미활성, 자동 재시도/알림/모니터링·P2·실제 평가 분리. |
| BV08 | 독립 후보 검증·버전 표현 | PASS. active index와 validation total/passed 1286/1286 및 관계 9/컬럼 97/API 40/UI 8/공통 영역 4/컴포넌트 11 일치. 제품 gate 22/22는 원본 상태 검사, 실제 실행 0/22. 과거 snapshot과 현행 문서 pin 구별. |
| BV09 | SV 기준·증거 | PASS_WITH_CLARIFICATION. SV-C-038~044 7개, 상위 원본 version 0.3과 V0.3.1 검증 보완 및 measurement 0.2.1 연결 확인. 실제 평가/수치 합격선 미승인. 기존 증거 적용 원칙은 §2에 명시. |
| BV10 | 기존 팀 근거 및 기록 | PASS. PR #69 및 #73 메타데이터, R05 최신 회신 comment 7305823986 존재 확인. R02/R04 main, R03/R05 고정 브랜치 산출물 확인. 기존 배정/owner/부분 ACK 유지; 이번 비교에서 새로운 팀 ACK 판단하지 않음. |
| BV11 | 공식 CI | NOT_VERIFIED. f54cd10 combined status 0건, PR-triggered workflow runs 0건 반환. 성공/실패 판정 불가. Actions 전체 이벤트/향후 실행을 확인했다는 의미 아님. |

10개 기준선 직접 검토 항목 적합(8 PASS + 2 명시 보완), CI 1건 미확인. 이는 설계안의 기능·제품 시험 결과가 아니라 검토 기준선 자체의 구성 및 권위 대조 결과다.

## 2. 현행 참조 우선순위 명시 보완 (공통 정책 변경 없음)

### BV-D01: 공통 CP 직접 링크의 시간적 차이

공유 문서의 '12/1 CP' 링크 40650bcd는 기존 전원 검토에 사용한 역사적 원장이다. 현행 공통 기준선의 catalog CP는 [86dcbd6f 공통 정책 원장](https://github.com/ik-e/chaja-you/blob/86dcbd6f0ae0f8a1380a6c22cd1fe1e60022a73e/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-policy-ledger.json) (blob a2c40330f197f4c409a65103e85d88e04c556717)으로 고정한다. 두 원장을 직접 비교: 차이 CP-10/11/14 및 baseline_recheck_application, 나머지 정책과 semantic_application 불변. 17개 정책행 중 독립 유지 10개, 나머지는 통합/참조. 현행 C01~08과 공유 문서의 우선순위는 그대로이며, 이전 40650bcd는 기존 팀 검토와 delta의 근거로만 적용한다.

- CP-10: 안전·실현·편의성 비저하 조건부 동일 기기 미저장 복구(SC01/OV07), 정상 경로 선택 강제 금지, 상세 검증 전 비활성.
- CP-11: 계정/레슨의 삭제 상태와 관계/저장본/자료 파기를 구별. 연결 해제만으로 반영값/등록물 관계 자동 변경 금지. 미수락 삭제·해제 종료 시 신규 수락 제한 재평가.
- CP-14: SNS 인증 상태 재사용은 동일 사용자·명시 목적·플랫폼/계정/업무·승인 기간 및 실제 허용·안전·합의 조건 충족 시만 후보. 무단 승계 및 종료 후 장기 이용 금지. H02 유지.

### BV-D02: V08/V09의 실제 적용

[서비스 기준 V0.3.1 검증 보완](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/19-SV-VERIFICATION-FOLLOWUP.md) 및 [측정·증거 V0.2.1](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/measurement-v0.2.json)을 직접 확인. V08/V09 판단에는 다음 기존 규칙을 적용한다: 평가 목적/단계와 정확한 대상·조건, 관측 전 독립 검토한 필수 적용 목록과 증거, 누락/중복/충돌/비적용/불명 구별. 7개 상위 기준을 평균 또는 단일 점수로 합산하지 않음. 알려진 필수 실패를 다른 성과·증거 결측 또는 HOLD로 상쇄하지 않음. READY는 설계/구현 준비 범위 판단이며 실제 가치 달성/제품 FULL 판정 아님. 실제 평가 및 수치 목표는 별도 승인. 기존 규칙 명시이며 신규 평가 절차/지표/목표/DB 추가 없음.

## 3. 직접 조회 기록

공유 문서 링크 순서(1~25)의 blob:
```
1 b2bb98a93b54999ae370333349b10d0a80e7e497
2 d3cac078a8e0d1898e0e249e670327497c657b07
3 a802e9bb5c73e329ff069a0bb86b2d319bcb59ce
4 804f20270501cc87f18393b250ba8428e76fd2bb
5 3a8375ee9c052dafe2f799fd24a32c20da71c22e
6 477367fd2f5a9a672522183993ef27c36420d9b6
7 94691cfce3c731449fc830c27920f09d16fe16a8
8 48a52b9d85220ad06512de666eb1f51d3144c01e
9 448c679922d381e6afbd7c0b425c8469a4f7df09
10 6b4a0ceb20968ed5f13eb21942ba25d53a4cabef
11 8cc42453b53fcad98b2386f944a14b9f0ab664cc
12 6d07d940588ac7a53fb326a3a6d3e97301a3d993
13 ad0ae0e0fe7fcd4828e69acb611108a053c6c633
14 5cf5b7aaf533fd2898118da489ff44c0732a87df
15 5ce5b189d09981f9f952029d0d8f9272bfb3cb6d
16 11acd9f90e7085ec6055c6e67163ee7fc6834aed
17 8b8a62ef259cac23df8207c0060c5e97b78c235d
18 2708c992a89953e0c4264cbfa98d780818253dc9
19 7aa2c4a9c5611dfa8687f5d3436e53b4de770df0
20 ad1cf54d6ea4ee87216a913f8360d08b844a09b9
21 caee0c1ba75df0508d222968d2845fda6e4d7068
22 17328f69587303acf6c611ad058cc0ae56c28690
23 d3e26d72a4c7875a88e060b589355e6d6ffda125
24 8cd5faa5d552a5ccdffcc1cfec036fb47ad44a76
25 b4dde5954191538668649cfd54e4fe52b54c1efd
```
활성 인덱스의 나머지 9개:
```
contract 2d6d786a523d97355da13fa209de39b8ee7862bd
ddl f8e56f26d15a13b3a734b1083d37a2ae4c2b1677
dictionary cc6ca392d73e0bb40f31e6c1f56ec24c0f57f033
structures bd379765a0daf912d3ac2c1a30e33d8628f81bd0
exchange fa4d107a5428512d6625f532c39ea579b586c301
trace 74b2a6f823834edbb6592db7bbcfed1c27340dc7
operations e35f6ba48a53219c7567f63dad2ffdaaaaf40513
replay 2ac3773d803debd89f047e693d3304bfec1d2e9a
work_units fec9a2b23f92e7cc5846b78d95b172a88a20b319
```
추가 직접 조회: 현행 CP a2c40330f197f4c409a65103e85d88e04c556717, ADR-004 JSON 193eae3651143d61f42c7019115ceb5b3ce49ff1, SV-M 96b48b11affa7e9afb1723466cc06677a0a9580a, SV-V bab7bdbb74369d64f215658043f3030b448b976c. 직접 참조 25 + 활성 추가 9 + 추가 정책/증거 4 = 고유 파일 38개. 상위 공통 catalog 35개는 기존 기준선 검증 기록 F01 재사용(이번에 모든 하위 링크를 재귀 전수 검사한 것은 아님). 팀원 파일의 내부 모든 링크 및 실질 설계·계약·제품 구현 검증은 이후 작업.

## 4. 종료 및 다음 작업

R01-I01의 참조·기준·권위·범위 검증 완료, 명시 보완 두 건 적용. 공식 CI 결과 미확인으로 별도 추적(실패나 통과 주장 없음). 기준선 활용에 영향 있는 차단 결함 없음. 기존 공유 문서와 팀원 작업을 유지하고 본 기록을 함께 참조. R01-I02 기획·서비스 범위 검증으로 진행 가능. 기존 TASK/PR 상태·기한·팀 소유 원본·제품 변경 없음. main 병합 없음.
