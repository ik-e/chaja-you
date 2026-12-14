# 탈잉 — R03 산출물 기반 플랫폼 레퍼런스

**R01 검토 작업본. 독립 검증 및 팀 합의 전.** [JSON 원본](taling.json) · [작성 기준](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) · [R03 체크리스트](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) · [R03 근거 색인](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) · [기존 통합 JSON](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json).

기존 조사에서 식별한 등록물 및 상태 유지.

R03의 화면 ID·관측 조건·전이 판정 유지. 기존 R01 통합 자료와 팀원 보고로 필드 및 동작을 보완한다. 보고를 직접 관측 또는 전체 CRUD 성공으로 승격하지 않는다. 관측 당시 조건과 실제 필수 접근 조건은 다르다.

## 1. 페이지 전이도

실선: 해당 한정 관측 분기. 점선: 기존 보고/부분 전이(보고에 등장하는 후보 화면 포함). 실제 도착이 미확인인 동작은 연결하지 않고 전이표에 표시한다. 동일 화면 내 값 변화 역시 전이표 참조. 노드의 상태는 관측 당시 조건이며 필수 접근 조건이 아니다. 연결선은 목적·대상·조건·동작. JSON 규칙에서 파생.

```mermaid
flowchart TD
TALING_P01["P01 대표 홈<br/>https://taling.me/ (R03 비고/관측 여부는 근거 참조)<br/>관측: 관측 상태 미확인"]
TALING_P02["P02 로그인 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
TALING_P03["P03 탈잉 스튜디오<br/>https://studio.taling.me/ (대표 주소, 정확 최초 경로 미확인)<br/>관측: 로그인(보고)"]
TALING_P04["P04 튜터 프로필<br/>미확인<br/>관측: 로그인 / 클래스 0건(후속 목록 보고)"]
TALING_P04_1["P04.1 이력 추가<br/>부모 P04(정확 URL 미확인)<br/>관측: 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
TALING_P04_2["P04.2 클래스 장소 추가<br/>부모 P04(정확 URL 미확인)<br/>관측: 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
TALING_P05["P05 내 클래스<br/>https://studio.taling.me/talent<br/>관측: 로그인 / 클래스 0건; 취소 뒤 0건"]
TALING_P05_1["P05.1 클래스 만들기 메뉴<br/>부모 P05<br/>관측: 로그인 / 클래스 0건; 취소 뒤 0건"]
TALING_P05_2["P05.2 생성 창<br/>https://studio.taling.me/talent#create-talent-p2p<br/>관측: 로그인 / 클래스 0건; 취소 뒤 0건"]
TALING_P06["P06 클래스 편집<br/>https://studio.taling.me/talent/{talentId} (탭 쿼리 별도)<br/>관측: 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
TALING_P06_1["P06.1 기본 정보<br/>부모 P06<br/>관측: 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
TALING_P06_2["P06.2 클래스 소개<br/>부모 P06<br/>관측: 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
TALING_P06_3["P06.3 회차·커리큘럼<br/>https://studio.taling.me/talent/{talentId}?tab=p2pCurriculum<br/>관측: 로그인(보고) / 기존 오프라인 1:1 보컬 클래스 TEMP"]
TALING_P06_4["P06.4 인원·수강료<br/>https://studio.taling.me/talent/{talentId}?tab=p2pPricing<br/>관측: 로그인(보고) / 기존 오프라인 1:1 보컬 클래스 TEMP"]
TALING_P06_5["P06.5 기타 설정<br/>부모 P06<br/>관측: 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
TALING_P06_6["P06.6 공지사항<br/>부모 P06<br/>관측: 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
TALING_P06_7["P06.7 일정·장소<br/>부모 P06<br/>관측: 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
TALING_P06_8["P06.8 저장 안내<br/>부모 P06<br/>관측: 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
TALING_P06_9["P06.9 심사 제출 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
TALING_P06_10["P06.10 클래스 삭제 확인<br/>부모 P06<br/>관측: 로그인(보고) / 본인 오프라인 TEMP 클래스"]
TALING_P07["P07 수강생 미리보기<br/>미확인<br/>관측: 로그인(보고) / 오프라인 1:1 클래스 TEMP"]
TALING_P08["P08 공개 클래스 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
TALING_P09["P09 파트너스 지원 설문 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
TALING_P04_ADD01["P04.ADD01 튜터 프로필 사진 선택·확인 영역<br/>부모 TALING-P04<br/>관측: 로그인 / 클래스 0건(후속 목록 보고)"]
TALING_P04_ADD02["P04.ADD02 튜터 소개 편집·확인 영역<br/>부모 TALING-P04<br/>관측: 로그인 / 클래스 0건(후속 목록 보고)"]
TALING_P03 -.->|"공통 · 튜터<br/>기존 튜터 로그인<br/>클래스 관리 진입"| TALING_P05
TALING_P03 -.->|"공통 · 튜터<br/>기존 튜터<br/>프로필 관리 진입"| TALING_P04
TALING_P04 -.->|"공통 · 튜터 이력<br/>기존 튜터<br/>이력 추가"| TALING_P04_1
TALING_P04 -.->|"공통 · 클래스 장소<br/>기존 튜터<br/>클래스 장소 추가"| TALING_P04_2
TALING_P05 -.->|"C · 신규 클래스<br/>로그인 튜터<br/>클래스 만들기"| TALING_P05_1
TALING_P05_1 -->|"C · 신규 오프라인 클래스<br/>T11AM<br/>오프라인 선택"| TALING_P05_2
TALING_P05_2 -->|"C · 미생성 클래스<br/>T11AM 0건<br/>취소"| TALING_P05
TALING_P05_2 -.->|"C · 신규 오프라인 클래스<br/>T10 또는 T11 오후 별도<br/>클래스명 입력 후 클래스 만들기"| TALING_P06
TALING_P05 -.->|"R/U · 기존 TEMP 클래스<br/>본인 대상<br/>클래스명 클릭"| TALING_P06
TALING_P06 -.->|"C/U · 오프라인 TEMP<br/>기존 편집<br/>기본 정보 탭 선택·카테고리/제목/사진/대상 입력"| TALING_P06_1
TALING_P06 -.->|"C/U · 오프라인 TEMP<br/>기존 편집<br/>소개 탭 선택·입력"| TALING_P06_2
TALING_P06 -.->|"C/U · 오프라인 TEMP<br/>기존 편집<br/>회차·커리큘럼 탭 선택·회차 입력"| TALING_P06_3
TALING_P06 -.->|"C/U · 오프라인 TEMP<br/>기존 편집<br/>인원·수강료 탭 선택·시간/가격 입력"| TALING_P06_4
TALING_P06 -.->|"C/U · 오프라인 TEMP<br/>기존 편집<br/>기타 설정 탭 선택·메시지/태그 입력"| TALING_P06_5
TALING_P06 -.->|"C/U · 오프라인 TEMP<br/>기존 편집<br/>공지사항 탭 선택·입력"| TALING_P06_6
TALING_P06 -.->|"C/U · 오프라인 TEMP<br/>T05/T06 입력 후<br/>변경사항 저장"| TALING_P06_8
TALING_P06 -.->|"R · 기존 TEMP<br/>편집 화면<br/>미리보기 선택"| TALING_P07
TALING_P06 -.->|"D · 본인 TEMP 클래스<br/>기존 편집<br/>클래스 삭제"| TALING_P06_10
TALING_P06_10 -.->|"D · 본인 TEMP 클래스<br/>T02/T03 별도 결과<br/>예, 삭제할게요"| TALING_P05
```

## 2. 페이지 및 전이 정의표

### 2-1. 화면·관측 조건

| ID · 화면 | 유형/상위 | URL (R03 판정) / 보완 | 관측 조건 | R03 전이 판정 / 근거 |
| --- | --- | --- | --- | --- |
| TALING-P01 · 대표 홈 | 페이지 | https://taling.me/ (R03 비고/관측 여부는 근거 참조) [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 대표 홈→스튜디오 전이 미확인 · [R03 TALING-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p01) |
| TALING-P02 · 로그인 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 실제 로그인·복귀 미확인(401 별도 요청 보고는 화면 인증 만료 아님) · [R03 TALING-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p02) |
| TALING-P03 · 탈잉 스튜디오 | 페이지 | https://studio.taling.me/ (대표 주소, 정확 최초 경로 미확인) [△] | 로그인: 로그인(보고); 계정: 튜터 계정; 신규 여부 미확인; 준비: 튜터 프로필 진입 기록; 개별 준비 완료 미확인; 등록물: 미확인; 기타: 스튜디오 | △ — 스튜디오→클래스·프로필 기존 영상 색인 · [R03 TALING-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p03) |
| TALING-P04 · 튜터 프로필 | 페이지 | 미확인 [X] | 로그인: 로그인; 계정: 기존 튜터 계정; 준비: 준비 전: 기본 이미지·소개 공란·전화 인증 완료 표시 → 준비 후: 사진·소개 입력·전화 인증 표시 유지; 등록물: 클래스 0건(후속 목록 보고); 기타: 준비 전후 캡처; 항목별 차단 결과 미확인 | △ — STEP02 준비 전후 캡처; 개별 미충족 차단/복귀 미확인 · [R03 TALING-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04) |
| TALING-P04.1 · 이력 추가 | 팝업 / TALING-P04 | 부모 P04(정확 URL 미확인) [△] | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 기본 정보 3가지 충족 보고; 이력 추가 미완료, 장소 추가 보고(각 화면별); 등록물: 오프라인 1:1 클래스 TEMP; 기타: 6개 입력 탭; 일정·장소 잠김 | △ — 이력 파일 요구 및 닫기 보고; 실제 추가와 선행 필요 미확인 · [R03 TALING-P04.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04-1) |
| TALING-P04.2 · 클래스 장소 추가 | 팝업 / TALING-P04 | 부모 P04(정확 URL 미확인) [△] | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 기본 정보 3가지 충족 보고; 이력 추가 미완료, 장소 추가 보고(각 화면별); 등록물: 오프라인 1:1 클래스 TEMP; 기타: 6개 입력 탭; 일정·장소 잠김 | △ — 장소 추가 201·표시 보고; 필수 선행 조건 미확인 · [R03 TALING-P04.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04-2) |
| TALING-P05 · 내 클래스 | 페이지 | https://studio.taling.me/talent [O] | 로그인: 로그인; 계정: 기존 튜터 계정; 준비: 튜터 기본 정보 3가지 충족(관측 JSON); 등록물: 클래스 0건; 취소 뒤 0건; 기타: 오프라인 선택; 쓰기 0건 | △ — T01/T04/T03 0→1→0 목록 결과; 생성/삭제 연속 ID 미확인 · [R03 TALING-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05) |
| TALING-P05.1 · 클래스 만들기 메뉴 | 메뉴 / TALING-P05 | 부모 P05 [O] / 기존 보고: https://studio.taling.me/talent | 로그인: 로그인; 계정: 기존 튜터 계정; 준비: 튜터 기본 정보 3가지 충족(관측 JSON); 등록물: 클래스 0건; 취소 뒤 0건; 기타: 오프라인 선택; 쓰기 0건 | O — T11AM 관측 JSON 메뉴→오프라인 생성창, 해당 분기만 확보(다른 유형 미확인) · [R03 TALING-P05.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05-1) |
| TALING-P05.2 · 생성 창 | 팝업 / TALING-P05 | https://studio.taling.me/talent#create-talent-p2p [O] | 로그인: 로그인; 계정: 기존 튜터 계정; 준비: 튜터 기본 정보 3가지 충족(관측 JSON); 등록물: 클래스 0건; 취소 뒤 0건; 기타: 오프라인 선택; 쓰기 0건 | △ — T11AM 취소→0건 직접 관측 기록; T10 생성→TEMP 1건 보고·T04; 원시 POST 미확보 · [R03 TALING-P05.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05-2) |
| TALING-P06 · 클래스 편집 | 페이지 | https://studio.taling.me/talent/{talentId} (탭 쿼리 별도) [△] / 기존 보고: https://studio.taling.me/talent/{talentId}?tab=… | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 기본 정보 3가지 충족 보고; 이력 추가 미완료, 장소 추가 보고(각 화면별); 등록물: 오프라인 1:1 클래스 TEMP; 기타: 6개 입력 탭; 일정·장소 잠김 | △ — TEMP 편집·저장·미리보기/삭제 보고, T02/T05/T06/T07. 심사·공개 미확인 · [R03 TALING-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) |
| TALING-P06.1 · 기본 정보 | 탭 / TALING-P06 | 부모 P06 [△] / 기존 보고: https://studio.taling.me/talent/{talentId}?tab=… (정확한 탭 쿼리 미확인) | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 기본 정보 3가지 충족 보고; 이력 추가 미완료, 장소 추가 보고(각 화면별); 등록물: 오프라인 1:1 클래스 TEMP; 기타: 6개 입력 탭; 일정·장소 잠김 | △ — T07 기본 정보 표시, 상위 P06 저장 참조 · [R03 TALING-P06.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-1) |
| TALING-P06.2 · 클래스 소개 | 탭 / TALING-P06 | 부모 P06 [△] / 기존 보고: 탭 쿼리 미확인 | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 기본 정보 3가지 충족 보고; 이력 추가 미완료, 장소 추가 보고(각 화면별); 등록물: 오프라인 1:1 클래스 TEMP; 기타: 6개 입력 탭; 일정·장소 잠김 | △ — 상위 P06 저장 참조, 소개 저장·재조회 전체 미확인 · [R03 TALING-P06.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-2) |
| TALING-P06.3 · 회차·커리큘럼 | 탭 / TALING-P06 | https://studio.taling.me/talent/{talentId}?tab=p2pCurriculum [△] | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 사진·인증·소개 개별 상태 미확인; 등록물: 기존 오프라인 1:1 보컬 클래스 TEMP; 기타: 회차 4 / 가격 탭 총 1회 표시(저장 전) | △ — R03 이전 4회차; 상위 P06 저장 및 T06 4회 표시, 동일 ID 전체 미확인 · [R03 TALING-P06.3](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-3) |
| TALING-P06.4 · 인원·수강료 | 탭 / TALING-P06 | https://studio.taling.me/talent/{talentId}?tab=p2pPricing [△] | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 사진·인증·소개 개별 상태 미확인; 등록물: 기존 오프라인 1:1 보컬 클래스 TEMP; 기타: 회차 4 / 가격 탭 총 1회 표시(저장 전) | △ — T05/T06 1→4회·45,000→180,000원, 상위 P06 저장 참조 · [R03 TALING-P06.4](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-4) |
| TALING-P06.5 · 기타 설정 | 탭 / TALING-P06 | 부모 P06 [△] / 기존 보고: 탭 쿼리 미확인 | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 기본 정보 3가지 충족 보고; 이력 추가 미완료, 장소 추가 보고(각 화면별); 등록물: 오프라인 1:1 클래스 TEMP; 기타: 6개 입력 탭; 일정·장소 잠김 | △ — 상위 P06 저장 참조, 태그·승인 메시지 재조회 미확인 · [R03 TALING-P06.5](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-5) |
| TALING-P06.6 · 공지사항 | 탭 / TALING-P06 | 부모 P06 [△] / 기존 보고: 탭 쿼리 미확인 | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 기본 정보 3가지 충족 보고; 이력 추가 미완료, 장소 추가 보고(각 화면별); 등록물: 오프라인 1:1 클래스 TEMP; 기타: 6개 입력 탭; 일정·장소 잠김 | △ — 상위 P06 저장/미리보기 참조, 공지 전체 저장·재조회 미확인 · [R03 TALING-P06.6](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-6) |
| TALING-P06.7 · 일정·장소 | 탭 / TALING-P06 | 부모 P06 [△] / 기존 보고: 탭 쿼리 미확인 | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 기본 정보 3가지 충족 보고; 이력 추가 미완료, 장소 추가 보고(각 화면별); 등록물: 오프라인 1:1 클래스 TEMP; 기타: 6개 입력 탭; 일정·장소 잠김 | L — STEP02 일정·장소: 오픈 상태만 사용 안내, TEMP 접근 제한; 오픈 후 미확인 · [R03 TALING-P06.7](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-7) |
| TALING-P06.8 · 저장 안내 | 상태 / TALING-P06 | 부모 P06 [△] | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 기본 정보 3가지 충족 보고; 이력 추가 미완료, 장소 추가 보고(각 화면별); 등록물: 오프라인 1:1 클래스 TEMP; 기타: 6개 입력 탭; 일정·장소 잠김 | △ — T05→T06 저장 상태 전후·T07 제출 가능; 연속 저장 원본 미확인 · [R03 TALING-P06.8](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-8) |
| TALING-P06.9 · 심사 제출 화면 후보 | 화면 후보 / TALING-P06 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 제출 버튼 활성(T07)만, 심사 제출 화면/결과 미관측 · [R03 TALING-P06.9](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-9) |
| TALING-P06.10 · 클래스 삭제 확인 | 팝업 / TALING-P06 | 부모 P06 [△] / 기존 보고: 상위 편집 URL | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 사진·전화 인증·소개 준비 완료(보고); 등록물: 본인 오프라인 TEMP 클래스; 기타: 심사 제출 안 함; 삭제 확인창 | △ — T02 확인창 및 T03 0건, 실행·대상 ID 직접 재접근 미확인 · [R03 TALING-P06.10](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-10) |
| TALING-P07 · 수강생 미리보기 | 페이지 | 미확인 [X] | 로그인: 로그인(보고); 계정: 기존 튜터 계정; 준비: 기본 정보 3가지 충족 보고; 이력 추가 미완료, 장소 추가 보고(각 화면별); 등록물: 오프라인 1:1 클래스 TEMP; 기타: 6개 입력 탭; 일정·장소 잠김 | △ — 미리보기 기존 보고, 공개/결제 아님 · [R03 TALING-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p07) |
| TALING-P08 · 공개 클래스 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 공개 클래스 결과 미확인 · [R03 TALING-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p08) |
| TALING-P09 · 파트너스 지원 설문 후보 | 별도 범위 | 미확인 [X] | 로그인: 미확인(외부 설문); 계정: 미확인(외부 설문); 준비: 설문 준비/동의 관측 보고; 클래스 선행 여부 미확인; 등록물: 클래스 등록물 해당 여부 미확인; 기타: 파트너스 지원 별도 업무 | — — 파트너스 지원 별도 업무, 클래스 CRUD 범위 미확정; 선행 여부 미확인 · [R03 TALING-P09](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p09) |
| TALING-P04.ADD01 · 튜터 프로필 사진 선택·확인 영역 | 하위 영역 후보 / TALING-P04 | 부모 TALING-P04 [△] | 로그인: 로그인; 계정: 기존 튜터 계정; 준비: 준비 전: 기본 이미지·소개 공란·전화 인증 완료 표시 → 준비 후: 사진·소개 입력·전화 인증 표시 유지; 등록물: 클래스 0건(후속 목록 보고); 기타: 준비 전후 캡처; 항목별 차단 결과 미확인 | △ — STEP02/03 준비 전후 기록; 별도 화면·개별 차단 미확인 · [R03 TALING-P04.ADD01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04-add01) |
| TALING-P04.ADD02 · 튜터 소개 편집·확인 영역 | 하위 영역 후보 / TALING-P04 | 부모 TALING-P04 [△] | 로그인: 로그인; 계정: 기존 튜터 계정; 준비: 준비 전: 기본 이미지·소개 공란·전화 인증 완료 표시 → 준비 후: 사진·소개 입력·전화 인증 표시 유지; 등록물: 클래스 0건(후속 목록 보고); 기타: 준비 전후 캡처; 항목별 차단 결과 미확인 | △ — STEP02/03 준비 전후 기록; 별도 화면·개별 차단 미확인 · [R03 TALING-P04.ADD02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04-add02) |


### 2-2. 목적별 동작 및 전이

관측=한정된 직접 분기/보존 행동 기록, 보고=팀원 보고, 부분=일부 화면·조건·행동만, 미확인=실제 전이/결과 미확인. 고정 수행 순서가 아니라 개별 규칙. 동작 문구는 관측상 대상 식별을 돕되 실제 DOM/요소 식별자가 없으면 미확인으로 유지한다.

#### 공통 — 인증·준비

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 계정 | TALING-P01 | 로그인 | 미확인(사용자 또는 플랫폼) · 스튜디오 진입 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 연속 전이 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p01) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 계정 | TALING-P02 | 비로그인/만료 | 미확인(사용자 또는 플랫폼) · 로그인·복귀 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 경로 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p02) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 튜터 | TALING-P03 | 기존 튜터 로그인 | 사용자 · 클래스 관리 진입 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P05 · 내 클래스 화면 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p03) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 튜터 | TALING-P03 | 기존 튜터 | 사용자 · 프로필 관리 진입 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P04 · 프로필 화면 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p03) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 튜터 이력 | TALING-P04 | 기존 튜터 | 사용자 · 이력 추가 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P04.1 · 증빙 팝업 및 닫기 기록; 선행 필요 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 클래스 장소 | TALING-P04 | 기존 튜터 | 사용자 · 클래스 장소 추가 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P04.2 · 장소 입력 창; 추가 201 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |

#### C — 등록

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 신규 클래스 | TALING-P05 | 로그인 튜터 | 사용자 · 클래스 만들기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P05.1 · 운영 방식 메뉴 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 신규 오프라인 클래스 | TALING-P05.1 | T11AM | 사용자 · 오프라인 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P05.2 · 오프라인 생성 팝업 실제 행동 JSON | 관측 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 다른 운영방식 | TALING-P05.1 | 멤버십/VOD/전자책 | 사용자 · 선택지 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 다른 유형 진입·규격 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 미생성 클래스 | TALING-P05.2 | T11AM 0건 | 사용자 · 취소 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P05 · 목록 0건 유지(생성 아님) | 관측 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05-2) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 신규 오프라인 클래스 | TALING-P05.2 | T10 또는 T11 오후 별도 | 사용자 · 클래스명 입력 후 클래스 만들기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06 · TEMP 1건/생성 201 보고; 동일 ID 연속 원문 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05-2) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 기본 정보 탭 선택·카테고리/제목/사진/대상 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.1 · 해당 탭 값 표시; 상위 저장 참조 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 소개 탭 선택·입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.2 · 소개 폼 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 회차·커리큘럼 탭 선택·회차 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.3 · 회차별 설명 칸; R03 이전 4회차 관측 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-3) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 인원·수강료 탭 선택·시간/가격 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.4 · 가격 표시; 저장 전후 회차 차이 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-4) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 기타 설정 탭 선택·메시지/태그 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.5 · 값 입력 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-5) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 공지사항 탭 선택·입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.6 · 선택 공지 입력 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-6) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 오픈 전 | 사용자 · 일정·장소 탭 접근 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 오픈 후 사용 안내; 접근 제한 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | T05/T06 입력 후 | 사용자 · 변경사항 저장 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.8 · 저장 안내; 총 횟수 1→4 및 가격 45,000→180,000 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-8) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 기존 TEMP | TALING-P06 | 제출 버튼 활성(T07) | 사용자 · 심사 제출하기 표시(클릭 없음) | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 제출 화면·접수·공개 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |

#### R — 조회

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 본인 클래스 목록 | TALING-P05 | 로그인 튜터 | 사용자 · 내 클래스 목록 확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P05 · 등록물 이름·상태 등 표시; 필터 전체 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 기존 TEMP 클래스 | TALING-P05 | 본인 대상 | 사용자 · 클래스명 클릭 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06 · 편집 화면 및 값 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 기존 TEMP | TALING-P06 | 편집 화면 | 사용자 · 미리보기 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P07 · 수강생 미리보기 표시; 공개 아님 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p07) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |

#### U — 수정

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 기존 TEMP 클래스 | TALING-P05 | 본인 대상 | 사용자 · 클래스명 클릭 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06 · 편집 화면 및 값 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 기본 정보 탭 선택·카테고리/제목/사진/대상 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.1 · 해당 탭 값 표시; 상위 저장 참조 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 소개 탭 선택·입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.2 · 소개 폼 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 회차·커리큘럼 탭 선택·회차 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.3 · 회차별 설명 칸; R03 이전 4회차 관측 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-3) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 인원·수강료 탭 선택·시간/가격 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.4 · 가격 표시; 저장 전후 회차 차이 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-4) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 기타 설정 탭 선택·메시지/태그 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.5 · 값 입력 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-5) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 기존 편집 | 사용자 · 공지사항 탭 선택·입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.6 · 선택 공지 입력 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-6) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | 오픈 전 | 사용자 · 일정·장소 탭 접근 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 오픈 후 사용 안내; 접근 제한 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 오프라인 TEMP | TALING-P06 | T05/T06 입력 후 | 사용자 · 변경사항 저장 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.8 · 저장 안내; 총 횟수 1→4 및 가격 45,000→180,000 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-8) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 운영 중 클래스 | TALING-P06 | 공개 상태 | 미확인(사용자 또는 플랫폼) · 수정 또는 삭제 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 경로/제약 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |

#### D — 삭제

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 본인 TEMP 클래스 | TALING-P06 | 기존 편집 | 사용자 · 클래스 삭제 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P06.10 · 삭제 확인 팝업 기록 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-10) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 본인 TEMP 클래스 | TALING-P06.10 | T02/T03 별도 결과 | 사용자 · 예, 삭제할게요 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | TALING-P05 · 목록 0건 보고; 동일 ID 연속 부재 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-10) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 본인 TEMP 클래스 | TALING-P06.10 | 삭제 확인창 | 미확인(사용자 또는 플랫폼) · 취소 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 취소 후 상태 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-10) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| 운영 중 클래스 | TALING-P06 | 공개 상태 | 미확인(사용자 또는 플랫폼) · 수정 또는 삭제 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 경로/제약 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |


### 2-3. 결과 판정

| 목적·대상 | 실제 관측/보고 결과 | 요청 완료 조건 | 기존 상위 판정/공백 |
| --- | --- | --- | --- |
| C · 오프라인 클래스 1건 | 임시 저장 및 재조회, 심사 제출 버튼 활성. 심사 제출은 누르지 않음. | 요청이 임시 저장이면 동일 클래스·저장값 확인; 심사 접수 요청이면 심사 접수 상태 확인; 공개 요청이면 운영·공개 상태 확인 | {"경로":"부분","입력":"부분","근거":"부분","남은공백":"심사 접수·공개·그룹·오픈 후 폼 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 임시 저장만 보고 근거 확보; 심사 접수/공개 미관측 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| U · 기존 임시 저장 클래스(튜터 프로필/장소는 별도 대상) | 저장 전 1회·45,000원 → 저장 후 4회·180,000원; 편집 다시 열어 값 일치 | 같은 대상의 요청 변경값 저장 후 재조회 일치 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"임시 저장 6개 탭 결과, 운영 중 분기·조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 임시 저장, 관측 6개 탭만; 운영 중 수정 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| D · 임시 저장 클래스 | R04 12/10 삭제 및 12/11 오전 목록 부재 보고(12/10 영상 01:05~01:28, 캡처 09/10) | 같은 대상 삭제 후 재조회에서 부재 | {"경로":"결과 기록","입력":"해당 없음 후보","근거":"부분","남은공백":"임시 저장 삭제 결과 보고, 취소/운영 중 분기 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 임시 저장 대상, R04 자체검증 보고; 운영 중 삭제 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| R · 내 클래스 목록·편집·수강생 미리보기 | 목록에 썸네일·이름·운영 방식·상태·등록일, 저장된 클래스 및 미리보기 표시 | 요청 대상과 상태·내용 식별 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"목록 및 편집·미리보기, 필터/운영 상태 전체 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 임시 저장, 본인 목록·편집·미리보기; 실제 공개 페이지 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |

## 3. 입력 폼 및 제약 정의표

실제 화면 식별과 전송 키는 별개. 반복 구조는 물리 입력칸 수와 다르며 모든 필드·서버 제약이 확보되었다는 뜻이 아니다. 공통 근거는 화면 그룹과 아래 출처 표에서 참조한다.

### TALING-P04 · 튜터 프로필

[R03 TALING-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 튜터 사진 · 튜터 프로필 | 이미지 | 선행 조건으로 보고 | 세부 규격 미확인 | 미확인 | 미확인 | R04_재입력, R05_영상, R05_기술; 화면 보고 |
| 전화 인증 · 튜터 프로필 | 인증 | 선행 조건으로 보고 | 상세 절차 미확인 | 미확인 | 미확인 | R04_재입력, R05_영상, R05_기술; 화면 보고 |
| 튜터 소개 · 튜터 프로필 | 문자열 | 선행 조건으로 보고 | 50~500자 보고 | 미확인 | intro | R04_재입력, R05_영상, R05_기술; R04 저장 보고 |

### TALING-P04.1 · 이력 추가

[R03 TALING-P04.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 증빙 파일 · 이력 추가 | 파일 | 필수 안내 | 심사 5~7일 안내; 파일 규격 미확인 | 미확인 | 미확인 | R04_재입력; 화면 보고 |

폼 공백: 전체 이력 필드, 실제 추가

### TALING-P04.2 · 클래스 장소 추가

[R03 TALING-P04.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04-2) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 우편번호 · 클래스 장소 추가 | 주소 검색 | 미확인 | 검색 선택 | 미확인 | zipcode | R04_재입력; 저장 보고 |
| 주소 · 클래스 장소 추가 | 문자열/검색 결과 | 미확인 | 주소 검색 | 미확인 | address | R04_재입력; 저장 보고 |
| 건물명 · 클래스 장소 추가 | 문자열 | 미확인 | 입력 방식 미확인 | 미확인 | buildingName | R04_재입력; 저장 보고 |
| 상세주소 · 클래스 장소 추가 | 문자열 | 미확인 | 상세 입력 | 미확인 | detailAddress | R04_재입력; 저장 보고 |

### TALING-P05.1 · 클래스 만들기 메뉴

[R03 TALING-P05.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 운영 방식 · 클래스 만들기 메뉴 | 단일 선택 | 필수 | 멤버십; 오프라인; VOD; 전자책 | 미확인 | 미확인 | R04_생성DOM; DOM/JS 보고 |

### TALING-P05.2 · 생성 창

[R03 TALING-P05.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05-2) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 클래스명 · 생성 창 | 문자열 | 화면 필수 표시; DOM required 속성 없음 | 화면 안내 10~30자, 한글/알파벳/숫자/쉼표/마침표/대시/공백; DOM maxlength=30, minlength·required·pattern 없음; 괄호 입력 시 제거 보고 | input[type=text][name=title] | 생성 POST /studio/talent 본문 title (R04 보고; DOM name과 별도) | R04_생성DOM, R04_이전, R05_영상; R04 12/11 오전 DOM 추출 직접 확인 + 12/11 오후 요청 보고 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 빈 값에서 생성 버튼이 회색으로 보인다는 R04 보고; DOM 추출 buttons.disabled=false 직접 확인. 서버 거부 미확인. | R04_생성DOM, R04_이전, R05_영상 |

### TALING-P06 · 클래스 편집

[R03 TALING-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)


**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 회차 변경 후 저장해야 수강료 총 횟수가 반영된 사례 | R04_재입력, R05_영상, R05_기술 |
| 관측한 오프라인 1:1에서 일정·장소 탭은 오픈 후 사용 가능 | R04_재입력, R05_영상, R05_기술 |

### TALING-P06.1 · 기본 정보

[R03 TALING-P06.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 상위 카테고리 · 기본 정보 | 선택 | 필수 | 취미·문화 관측; 전체 선택지 미확인 | 미확인 | PATCH /studio/talent/{id}/common 본문 mainCategory (R04 보고) | R04_재입력, R05_영상, R05_기술; 화면/저장 보고 |
| 하위 카테고리 · 기본 정보 | 선택 | 필수 | 보컬·작곡작사·악기 관측; 전체 선택지 미확인 | 미확인 | PATCH /studio/talent/{id}/common 본문 subCategory (R04 보고) | R04_재입력, R05_영상, R05_기술; 화면/저장 보고 |
| 클래스명 · 기본 정보 | 문자열 | 필수 | 10~30자; 생성 창의 제한 안내 참조 | 미확인 | PATCH /studio/talent/{id}/common 본문 title (R04 보고) | R04_재입력, R05_영상, R05_기술; 화면/저장 보고 |
| 클래스 썸네일 · 기본 정보 | 이미지 배열 | 필수 | 1~10장, 대표 이미지 필수, 파일당 10MB, jpg/jpeg/png, 권장 1280×720; 금지 이미지 안내 있음 | 미확인 | POST /studio/talent/{id}/media/image multipart: thumbnail/covers/isAgree; 입력 칸별 대응 재확인 | R04_재입력, R05_영상, R05_기술; 화면 안내/저장 보고 |
| 클래스 대상 · 기본 정보 | 문자열 | 필수 | 50~500자 | 미확인 | p2pTalentInfo.target | R04_재입력, R05_영상, R05_기술; R05 Elements 보고; R04 저장 보고 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 상위 카테고리에 따라 하위 목록이 변함 | R04_재입력, R05_영상, R05_기술 |

### TALING-P06.2 · 클래스 소개

[R03 TALING-P06.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-2) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 클래스 요약 · 클래스 소개 | 문자열 | 선택 | 최대 200자 | 미확인 | p2pTalentInfo.content | R04_재입력, R05_영상, R05_기술; 화면/저장 보고 |
| 상세 소개 · 클래스 소개 | 서식 HTML | 필수 | 글·이미지 배치; 상세 한도 미확인 | 미확인 | p2pTalentInfo.introduction | R04_재입력, R05_영상, R05_기술; 화면/저장 보고 |

### TALING-P06.3 · 회차·커리큘럼

[R03 TALING-P06.3](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-3) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 회차 · 회차·커리큘럼 | 정수 | 필수 | 회 단위; 범위 미확인 | 미확인 | p2pTalentInfo.totalSession | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독; 화면/저장 보고 |
| 회차별 설명 · 회차·커리큘럼 | 문자열(반복) | 필수 | 50~500자 | 미확인 | p2pTalentInfo.curriculum[].description | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독; 화면/저장 보고 |
| 회차별 파일/썸네일 · 회차·커리큘럼 | 파일(반복) | 미확인 | 최대 10MB 안내; 형식·필수 미확인 | 미확인 | p2pTalentInfo.curriculum[].thumbnail | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독; 화면/저장 보고 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 회차 수만큼 설명칸 생성 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| 순서 값 curriculum[].order 존재; 별도 사용자 입력 여부 미확인 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| 커리큘럼 1개 원데이, 여러 개 다회차, 심사 후 회차 변경 불가라는 화면 안내(R03 TL-3-2 00:02~00:04); 실제 심사 후 집행 미확인 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |

### TALING-P06.4 · 인원·수강료

[R03 TALING-P06.4](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-4) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 참여인원 · 인원·수강료 | 단일 선택 | 필수 | 1:1 / 그룹; 1:1 값 2; 그룹 하위 필드 미확인 | 미확인 | p2pTalentInfo.groupAvailable | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독; 화면/저장 보고 |
| 1회당 클래스 시간 · 인원·수강료 | 숫자 | 필수 | 시간 단위; 범위 미확인 | 미확인 | p2pTalentInfo.classTimePerSession | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독; 화면/저장 보고 |
| 시간당 가격 · 인원·수강료 | 숫자 | 필수 | 원; 최소 5,000원 안내 보고, 실제 거부 미확인 | 미확인 | p2pTalentInfo.price.price | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독; 화면/저장 보고 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 총 수강료 = 시간당 가격 × 회당 시간 × 총 클래스 횟수 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| 총 횟수는 저장 후 반영된 사례(1→4), 수강료 45,000→180,000원 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| 최종 가격에 세금과 공과 등 10% 포함 안내(스크린샷 직접 대조) | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |

### TALING-P06.5 · 기타 설정

[R03 TALING-P06.5](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-5) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 승인 메시지 · 기타 설정 | 문자열 | 선택 | 최대 500자 | 미확인 | p2pTalentInfo.message | R04_재입력, R05_영상, R05_기술; 화면/저장 보고 |
| 태그 · 기타 설정 | 문자열 배열 | 선택 | 최대 10개 | 미확인 | tag[] | R04_재입력, R05_영상, R05_기술; 화면/저장 보고 |

### TALING-P06.6 · 공지사항

[R03 TALING-P06.6](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-6) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 공지사항 · 공지사항 | 문자열 | 선택(화면 표시 직접 확인) | 1000자 카운터 직접 확인; 서버 실제 집행 미확인 | 미확인 | p2pTalentInfo.regionContent | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 11_notice.png 직접 대조 및 PATCH 키 보고 |

### 입력 미정의 화면

| 페이지 | 현재 판정 |
| --- | --- |
| TALING-P01 · 대표 홈 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p01) |
| TALING-P02 · 로그인 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p02) |
| TALING-P03 · 탈잉 스튜디오 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p03) |
| TALING-P05 · 내 클래스 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p05) |
| TALING-P06 · 클래스 편집 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06) |
| TALING-P06.7 · 일정·장소 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P06.7](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-7) |
| TALING-P06.8 · 저장 안내 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P06.8](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-8) |
| TALING-P06.9 · 심사 제출 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P06.9](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-9) |
| TALING-P06.10 · 클래스 삭제 확인 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P06.10](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p06-10) |
| TALING-P07 · 수강생 미리보기 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p07) |
| TALING-P08 · 공개 클래스 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p08) |
| TALING-P09 · 파트너스 지원 설문 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P09](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p09) |
| TALING-P04.ADD01 · 튜터 프로필 사진 선택·확인 영역 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P04.ADD01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04-add01) |
| TALING-P04.ADD02 · 튜터 소개 편집·확인 영역 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 TALING-P04.ADD02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#taling-p04-add02) |

### 관측 근거(공통 참조)

| ID | 조건/범위 | 원본 및 기존 보고 위치 |
| --- | --- | --- |
| R03_CHECK | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) |
| R03_INDEX | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) |
| R01_BASE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/taling.json) |
| R03_PRIOR | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) |
| R01_RULE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) |
| R04_재입력 | 로그인된 튜터, 오프라인 1:1 클래스, 임시 저장; 원본 접근·재판독 범위 확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_탈잉_튜터정보_클래스입력_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_탈잉_튜터정보_클래스입력_화면녹화_상세보고서_v0.2.md) |
| R04_이전 | 12/10 오프라인 임시 저장 클래스, 12/11 오전 읽기 재확인; 원본 접근·재판독 범위 확인 | [1](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/recordings/2026-12-10_R04_탈잉_MVP5단계_실제진행_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/taling-mvp-20261210) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L223-L250) / [4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_탈잉_MVP5단계_실제진행_화면녹화_상세보고서.md) |
| R05_영상 | {"계정":"사용자 본인 튜터 계정, 로그인 상태","등록물 상태":"오프라인 클래스 2개 모두 임시 저장(운영 중 0)","카테고리":"취미·문화 &gt; 보컬·작곡작사·악기(ID 45/207/481)","관측일":"영상 12/10, DOM 12/11, 네트워크 12/11"}; 가림 사본 파일 경로 Git tree 대조 완료; 이번 검토에서 영상 재생·내용 전수 재판독 미수행 | [1](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/README.md) / [2](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/탈잉/1-1_탈잉_스튜디오_진입.mp4) / [3](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/탈잉/1-2_튜터_프로필과_소개_편집.mp4) / [4](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/탈잉/2-1_오프라인_클래스_만들기_진입.mp4) / [5](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/탈잉/2-2_클래스_기본_정보_필수_항목.mp4) / [6](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/탈잉/3-1_클래스_요약과_상세_소개.mp4) / [7](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/탈잉/3-2_총_회차와_회차별_커리큘럼.mp4) / [8](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/탈잉/3-3-1_참여_인원과_수강료_입력.mp4) |
| R05_기술 | 원본 사례 참조; HTML/DOM/HAR 원본 미보존, 읽기 요청만 관측; 보고 기록 자체는 원본 아님 | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| R03_대조 | 원본 사례 참조; 기존 팀원 자료 재판독; 독립 실행 아님 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R05-PLATFORM-CROSSCHECK-20261211.json) |
| R04_생성DOM | 12/11 오전 읽기 재점검; 생성 팝업 DOM/화면; 팝업 DOM 추출과 스크린샷만; 전체 HTML/DOM/네트워크 미보존 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/taling-create-p2p-modal.dom.json) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/taling-create-p2p-modal.png) |
| R04_파트너스 | 지원 설문 별도 업무, 레슨 등록과 다름; 개인정보·입력 원문 복제 안 함 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_탈잉_파트너스_지원제출_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_탈잉_튜터정보_클래스입력_화면녹화_상세보고서_v0.2.md#L141-L215) |
| R04_직접재판독 | 기존 공개된 조사 화면의 스크린샷 직접 재판독; 실행·원시 통신 재검증과 다름; 원본 접근·재판독 범위 확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/09_price_before_save.png) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/14_price_after_save.png) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/08_rounds_curriculum.png) / [4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/11_notice.png) / [5](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/12_schedule_locked.png) |

## 미확인 및 검증 범위

- 심사 제출·접수·공개, 운영 중 수정/삭제
- 그룹 클래스 및 다른 운영 방식의 전체 폼
- 오픈 후 일정·장소 폼
- 서버 거부/경계값 및 읽기 응답과 저장 필드 1:1 대응
- 원문 HTML·DOM·네트워크 및 동작 기록 접근
- 전체 화면/업무별 직접 원본 대조와 공동 판정 필요; 근거 파일 위치 확인은 내용 검증과 구분.

경로·입력·근거 완전성 확정 전. 제출된 R03 문서와 기존 구조화 자료의 대조/정의이며 원본 영상 전수 재생·HTML/DOM/HAR·서버 집행·실제 외부 실행 및 독립 검증은 수행하지 않았다.
