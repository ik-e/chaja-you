# 구현 전환 검토안 — R01 / RB-20261202-01

> RB-03 보완: M05/A15의 활성 HTTP 계약은 `GET /v1/commands/{kind}?request_key=...`. path/query 통합 64/256 검증 및 exact UTF-8 round trip, duplicate/invalid query 차단, 조회 무부작용과 same-key/digest replay 시험을 포함한다. [근거](R01-R03-R05-REVIEW-INTAKE-RB02.md). 기존 제품 비교 근거·D05 승인 조건·HOLD는 유지.

2026-12-02. 고정 설계 `8d9c667bc293058574bb0aa99f102aa0408d56e4`. **DRAFT_FOR_TEAM_REVIEW / NO_PRODUCT_CHANGE / NO_TASK_ASSIGNMENT**.
목적: 기존 제품의 검증된 부분을 재사용하되 실제 계약 차이를 구별. 40 API를 작업 그룹으로 나눈 것은 전환 매핑이지 40개 신규 HTTP 구현 의무 또는 기존 API 폐기 승인 아님. 실제 구현·이관·실외부 실행은 별도 승인/수용.

## 확인한 기존 제품/팀 근거
- R03 [lessons.py](https://github.com/ik-e/chaja-you/blob/d36ef0255e653824f21695e70aa13b52346204e8/product/lesson-registration/src/lesson_registration/app/lessons.py), [HTTP](https://github.com/ik-e/chaja-you/blob/d36ef0255e653824f21695e70aa13b52346204e8/product/lesson-registration/src/lesson_registration/app/http/lessons.py) 직접 코드 읽음. 8개 lesson HTTP route, 자체 제공된 9 집계 테스트 기록은 보고 근거이지 재실행 아님.
- R02 [상세안](https://github.com/ik-e/chaja-you/blob/2ae86c26007341eba9ddc0685523f47e5725ca6a/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md): 기존 12관계 + source revisions/edits 및 저장/등록 연결 이관, 439~491줄. 9관계 후보에 대한 PG 실제 이관 검증 아님.
- R04 [일일 기록](https://github.com/ik-e/chaja-you/blob/27fc6e63ecf65be37e4e436deb2033a09e740bb7/docs/members/R04/daily/2026-12-02.md)만 tip에서 확인. 전체 UI 제품 소스/소비자 목록과 브라우저 검증 미확인.
- R05 [3개 플랫폼 상세안](https://github.com/ik-e/chaja-you/blob/a090852b961484a3f83e9643d53855483e76b1a6/docs/artifacts/planning/lesson-registration-20261126/R05/three-platform-detail-design-20261130.md): 기존 임시저장 크몽/탈잉, 숨고 제공 서비스 추가 조사, 실제 접수/추가·안정 ID·허용·readback HOLD. 새 최초 등록의 실제 검증 근거 아님. 제품 runtime 전체 코드 확인 미완.
- main `16b76dc` 가이드 보존, 이전 팀 tip 이후 RB 기준 회신 새 커밋 확인되지 않음. Discord 회신은 직접 접근/확인하지 않음.

## 실제 코드에서 확인한 기존 차이
| ID | 유지·수정·추가·제거 후보 | 실제 근거 및 전환 수용 조건 |
|---|---|---|
| OG-D1 / A10/11/15 | 유지: owner 확인, generation, token 길이. 수정: 정확 command/digest replay와 현재값 독립, CAS/edit/latest basis; legacy NULL 첫 정상화 및 no-change. | lessons.py 171–215: 동일 generation+content만으로 이전 저장 취급, 정확 token 비교 없음, ACTIVE 확인 먼저. 정확 같은 키/다른 키·동일 값·실패·응답 유실 시험. |
| OG-D2 / A12/13 | 유지: 원자 최신 저장/영수증. 수정: 선택 LATEST만 저장, DRAFT 독립. 추가: first latest·직접 content·정확 discard. 기존 /revisions 소비자 이관 후 처리. | 243–336: draft 필수, 동일 값 reject, is_open=0; HTTP 84–99. FROM_DRAFT/CREATE/UPDATE_CONTENT, no-change, 명시 A13 및 기존 소비자 시험. |
| OG-D3 / A18 | 유지: 대상·계정 식별, 확인 필드만 merge. 수정: 정규 대상/binding과 개별 field anchor·시점·근거. | 369–413: 전체 row confirmed_at/registration_id 갱신. partial 이후 오래된 필드의 시간/근거 불변, 다른 계정·환경·binding 차단. |
| OG-D4 / A26/27/W04/A17 | 유지: 영향 확인, 동일 키/영수증, 4종 집계. 수정: 실제 레슨-업무 관계·정확 경합, LC 논리 종료 및 역사 조회. 제거 후보: 레슨 일괄 30일 폐기 실행 경로(검증·승인 전 실제 삭제/스케줄러 변경 없음). | 160–167 injected callback, 415–509 DELETING·draft close·30일 purge, 511–540 injected summary. 정확 연결/완전 모집단; 실제 기존 업무 보호/직접 DELETED·조건부 정리·공유 참조·계정 상실 시험. |
| M05 / A15/12/27 | 유지: owner kind key read only, used key 보호. 수정: 기존 kind/길이/응답 상태와 v0.3 일치·소비자 이관, unresolved 자동 해제 근거 검증. | HTTP 84–109,120–134: 128자/두 종류만. lessons.py 253–291 lease takeover 및 예외 시 reserved DELETE; 349–367 receipt expiry. 실제 원자 noncommit 증명과 권한·경합 확인 필요; 단순 timeout/예외만으로 안전성 단정 금지. |

## 전환 그룹 (정확 40개 논리 API, 중복 없음)
| 그룹 | 협업 대상(제안) | API | 의존 | 작업 의미 | 구현 비교·방향 | 수용 조건 | IF |
|---|---|---|---|---|---|---|---|
| T01 | R02/R03 | A01,A02,A03,A04,A05,A06 | TX01A/AC02/07 | 자체 계정·소유·세션/설정 | 기존 자체 인증/identity provider 실제 구현 대조 필요; 비밀번호 및 세션 경계 유지 | own owner/lifecycle 확인, 설정 영수증, 계정 삭제 후 접근 차단 | IF-01/02 |
| T02 | R02/R03 | A07,A09,A10,A11,A12,A13,A14,A15,A35 | TX01B/AC05/07/10 | 레슨 3본·자료·정확 명령 | R03 현재 draft/confirm/read/command 구현 활용; /revisions→/latest, 128→256/64, DRAFT_SAVE·별도 discard 및 first latest; 아래 D1/D2/M05 | 정확 명령·CAS·legacy NULL·동일 내용·부분 실패, 자료 권리/격리, UI 계약 | IF-01/02/03/07 |
| T03 | R02/R03 | A16,W01,W02 | TX02A/I1/I2/AC03/04/05/07 | 지원 범위/선택·정보 준비 | 기존 제품 H1~H5 및 R02 정보 준비 계약 대응, 실제 소비자 상세 경로 재확인; 7개 후보 registry, 새 work-only 재사용 RB-006 | 두 플랫폼 공통값/부분 override, 정확 조건·가격, 준비/지원/권한 독립, 전환 UI | IF-01/02/03/04/07 |
| T04 | R03/R05 | W03,A19,A20,A22,A23,A30 | TX03A/TX04A/TX05A/I3/AC08/09 | 외부 인증·정확 계정/대상·접근 폐기 | H6/H8, 원격 runtime/adapter 및 기존 인터페이스 재사용 여부 실제 확인; R05 3개 설계는 조사 근거/제안이지 실제 허용 아님 | owner/generation/expiry/permit/cleanup, no secret, exact binding/locator | IF-01/02/04/05/06 |
| T05 | R03/R05 | W04 | TX02B/I4/AC03/07/08 | 명시 업무 수락·실행 경계 | 기존 H7 명시 수락/결과 보존 활용 가능성 확인; 확정 집합 1회/동결, 독립 효과와 읽기·permit; R05 실제 HOLD | zero/partial/full·재시도·경합·fence, 실제 허용 별도 | IF-01/02/05/06/08 |
| T06 | R03/R02/R05 | W05,W06,A17,A18,A25,A32 | TX04A/I5/AC06/07 | 관측·정확 결과/반영·이력 | R03 등록 집계와 record_applied 활용 후 실제 관계/필드별 근거 전환; D3/D4/RB-004/005 | 전체 모집단·고유 ID, 필드별 근거·partial/UNKNOWN/late evidence·현재/과거, 저장 GET 무외부 호출 | IF-01/02/04/05/08 |
| T07 | R02/R03 | A21,A24,A26,A27,A28,A29,A31,A33,A34 | TX05A/AC02/03/07/11 | 정확 영향·논리 종료/해제 | 현행 retire/impact 활용 범위 확인; 기존 일괄 30일 파기 비채택, 정리 필요 조건·참조 보호; 외부 삭제는 별도 W04 | 종료-수락 경합, 논리 종료·공유 보존·기존 결과·권한 차단, H04 별도 | IF-01/02/04/05/08 |

R04는 모든 소비자 영역의 실제 화면/계약·전환 테스트 참여. 여기의 역할은 검토 제안이며 canonical TASK 책임자를 지정하지 않음.

## 병렬 구현 전환의 의존 순서 (설계 승인 후)
- P0: 공통 ID/권한/JSON schema/오류/영수증/테스트 fixture 및 기존 H1~H9 대응표, 9관계 이관 계획·기존 소비자 동의. R02/R03 주 협의, R04/R05 소비자 검토.
- P1 병렬: T01/T02 정본 데이터·자체 권한(기반) / T03 정보 준비 및 registry pure/mock / T04 원격 runtime와 인증·관측 mock / R04 기존 UI에서 모의 계약·화면 준비. 데이터 의존 작업은 인터페이스 fixture로 진행, 실제 외부 활성화 금지.
- P2: T05 exact admission, T06 실제 정본 연결/관측·결과, T07 종료/경합. P0 및 필요한 P1 계약·실행 경계 충족 후 연동. UI는 저장 조회·오류/partial·legacy와 함께 검증.
- P3: PG/HTTP/브라우저 통합, MVP 크몽 경로 실제 허용·권한·독립 readback, 실제 가치 검증. 크몽 최초 등록 MVP와 기존 임시저장 제출의 증거를 혼동하지 않음.
- H04/H05/H06 등 HOLD는 해제 근거와 담당 동의 전 활성화 금지. D05 기존 제품 계약 변경 승인 별도. 기존 API 병행/호환 adapter 필요성은 실제 소비자 목록으로 판단; 중복 영구 정본/무근거 dual-write 금지. 이관 전 백업·검증·복원 검증(권리/폐기 별도), legacy orphan/불확실 근거 격리. 기존 데이터에서 실제 없는 ID·토큰·반영 확인을 만들어내지 않음.

## 범위 및 한계
기존 4개 OG 차이 재확인, M05 구체화, 40 route 전환 그룹 전수 검사. 모든 팀 제품 코드와 배포/실제 DB/HTTP/browser/provider는 읽거나 실행하지 않았음. 새 DB 관계/route/기능 승인 아님. 실제 수용·성능·이관·외부 허용, 팀 직접 IF 및 R01 최종 확정 별도.
