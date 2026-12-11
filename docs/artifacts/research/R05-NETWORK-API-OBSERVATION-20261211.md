# 7개 플랫폼 레슨 등록 관련 네트워크/API 관측 (읽기 전용)

2026-12-11 11:38~11:55 KST 관측 · R05 · 팀 교차 검토 전

[구조화 원본](R05-NETWORK-API-OBSERVATION-20261211.json)

## 기준과 범위

- **기준**: R01 브랜치 `r01/platform-evidence-standard-20261210`(`8622242`). HRESP-20261210-02의 추가 수집 자료 "네트워크/API — 실제 관련 요청/응답의 URL·메서드·본문·상태·결과"를 수집하고, HRESP-20261211-01·02에 따라 **관측 자료**와 **관측 사실**을 나눠 적는다.
- **수집한 것**: 페이지 진입이나 화면 전환 때 브라우저가 실제로 보낸 요청. 같은 GET 요청을 다시 보내 응답 구조를 확인한 경우는 "출처"에 따로 표시했다.
- **하지 않은 것**: 입력, 임시저장, 저장, 제출, 삭제. 이 요청들은 실제로 실행해야 관측되므로 R01 승인 전까지 공백으로 둔다(HRESP-20261210-02 4항 5번).
- **보안**: 쿠키, 토큰, 사용자 ID, 닉네임, 작성한 내용의 값은 기록하지 않았다. 경로 안의 개인 식별값은 `{gigId}`처럼 바꿨다. 원본 HAR 파일과 응답 원문은 개인정보와 인증값이 섞여 있어 저장하지 않았다. 응답은 구조(키·타입)와 플랫폼이 정한 값(선택지·범위)만 기록했다.
- **공통 관측 조건**: 사용자 본인 계정(R05)으로 Chrome에 로그인된 상태. 광고·분석·알림처럼 업무와 관계없는 요청은 뺐다.

## 플랫폼별 요약

| 플랫폼 | 방식 | 이번에 확인한 핵심 | 응답 본문 |
| --- | --- | --- | --- |
| 크몽 | REST API(`api.kmong.com`) | **편집 화면이 서버에서 폼 정의와 검증 규칙을 받는다**(필수·길이·개수·가격 범위). 하루 제출 5건·보유 100건 한도, 상태 코드 6종 | 구조 확인 |
| 탈잉 | REST API(`api.taling.me`) | 클래스 편집 모든 탭이 `GET /studio/talent/{id}` 하나로 데이터를 받음. 카테고리 트리 API | 구조 확인(목록은 미확보) |
| 숨고 | REST API(`api.soomgo.com`) | 프로필 화면 진입 시 요청 목록 | 미확보(재요청 불가) |
| 프람피 | 서버 렌더링 + 폼 POST | 레슨 분야 선택지를 JSON으로 받음(`/partners/service/레슨/음악/`, 36개) | 구조 확인 |
| 힙합플레이야 | 서버 렌더링 + 폼 POST | API 없음. 등록은 `write_update.php` multipart POST 구조 | HTML |
| 힙합LE | 서버 렌더링(Rhymix) + 폼 POST | API 없음. 등록 `procBoardInsertDocument`, 자동 저장 `editor.procEditorSaveDoc` | HTML |
| 뮬 | — | **이번 조사에서 제외** | — |

뮬은 약관 제20조와 사이트 하단에 "동의 없는 자동 수집 금지"가 있다(R05 TASK-063 기록). 브라우저 자동화로 요청을 수집하기 전에 R01 판단이 필요하다.

## 1. 관측 자료

| ID | 플랫폼 | URL | 화면 | 관측 조건 | 이전 행동 |
| --- | --- | --- | --- | --- | --- |
| NW-KM-01 | 크몽 | `kmong.com/my-gigs` | 내 서비스(목록) | 전문가 계정, 등록 서비스 3건 모두 승인 전(TEMP) | 주소 직접 이동 |
| NW-KM-02 | 크몽 | `kmong.com/my-gigs/edit/{gigId}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 서비스 편집 | 기존 임시 저장 보컬 레슨 | 목록에서 편집 링크 클릭 |
| NW-TL-01 | 탈잉 | `studio.taling.me/talent` | 내 클래스 | 튜터 계정, 임시 저장 2개 | 주소 직접 이동 |
| NW-TL-02 | 탈잉 | `studio.taling.me/talent/{talentId}` | 클래스 편집 5개 탭 | 12/10 임시 저장, 대부분 미입력 | 클래스명 클릭 → 탭 4개 차례로 클릭 |
| NW-SG-01 | 숨고 | `soomgo.com/profile` | 고수 프로필 | 대표 서비스 보컬 레슨 등록됨 | 주소 직접 이동 → '내 소개 편집' 열고 닫음 |
| NW-PP-01 | 프람피 | `prompie.com/partners/profile/me/{section}/` | 프로필 하위 화면 10개 | 기존 전문가 계정 | 각 화면 HTML GET(스크립트 미실행) |
| NW-PP-02 | 프람피 | `prompie.com/partners/profile/me/services/` | 제공 레슨 분야 | 보컬·랩 레슨 등록됨 | 카테고리 select를 '음악'으로 변경(저장 없음) |
| NW-HP-01 | 힙합플레이야 | `hiphopplaya.com/g2/bbs/board.php?bo_table=advertise` | 홍보 게시판 / 글쓰기 HTML | 11:13 사용자 로그인 | 목록 이동, 글쓰기 HTML GET |
| NW-LE-01 | 힙합LE | `hiphople.com/market/category/27718911` | 레슨 목록 / 쓰기 HTML | 이전 자동 저장본 있음 | 목록 이동, 쓰기 HTML GET |

### 요청 목록

**크몽 — 내 서비스(NW-KM-01)**

| 메서드 | URL | 상태 | 응답 구조 |
| --- | --- | --- | --- |
| GET | `api.kmong.com/gig-app/seller/gig/v1/registration-limit` | 200 | `appliedDailyLimitCount`(5), `appliedHoldingLimitCount`(100), `dailySubmittedCount`, `holdingCount` |
| GET | `api.kmong.com/gig-app/seller/seller-dashboard/v1/gigs/registration-status-counts` | 200 | `statusCounts[{status, count}]` — status: TEMP·WAITING·SELLING·SELLING_HIDDEN·REJECTED·SUSPEND |
| GET | `api.kmong.com/gig-app/seller-profile/v1/seller-profiles?sellerNickname=…` | 200 | 미기록 |
| GET | `api.kmong.com/user-app/user/v1/users/penalty` | 200 | 미기록 |
| GET | `kmong.com/api/user/v2/seller/settings` | 200 | 미기록 |

서비스 목록 항목 자체를 받는 별도 API 요청은 관측되지 않았다. 서버 렌더링으로 보이지만 미확인이다.

**크몽 — 서비스 편집(NW-KM-02)**

| 메서드 | URL | 상태 | 응답 구조 |
| --- | --- | --- | --- |
| GET | `…/gig-module/v1/gig-modules/form/{gigId}/draft?rootCategoryId&subCategoryId&thirdCategoryId` | 200 | 5개 그룹 × 모듈. 모듈 = `{id, type, guidelines[], isOverwritable, validation{isRequired, count{min,max}, length{min,max}, price, day}, valueData}` |
| GET | `…/gig-module/v1/gig-modules/form/{gigId}/status` | 200 | `{gigId, status}`(관측값 TEMP) |
| GET | `…/gig-module/v1/gig-modules/form/{gigId}/authentication` | 200 | 인증 관련 값이라 기록 안 함 |
| GET | `…/gig-module/v1/gig-modules/form/categories` | 200 | `items[{id, name, depth, items[]}]` |
| GET | `…/gig-module/v1/gig-modules/form/forbidden-keywords?categoryIds&forbiddenKeywordType=GIG_TITLE·GIG_DESCRIPTION·GIG_SEARCH_KEYWORD` | 200 | `items[{categoryId, keyword, type, warningMessage}]` |
| GET | `api.kmong.com/gig-app/place/v1/places` | 200 | `places[{rootPlaceId, placeName, subPlaces[]}]` |

**탈잉(NW-TL-01·02)**

| 메서드 | URL | 상태 | 응답 구조 |
| --- | --- | --- | --- |
| GET | `api.taling.me/studio/talent/list?page=1&limit=10&type=&status=opened` | 200 | 미확보. 쿠키만으로 다시 요청하면 401(code 4000) |
| GET | `api.taling.me/studio/talent/{talentId}` | 200 | `data{title, status, mCategory, cateMain, cateSub, minPerson, maxPerson, groupAvailable, time, totalTimes, level, isPrivateClass, fileProvideType, priceDisplayUnit, isSelfRefundable, talentDetail, talentImage, talentCurriculum[], talentPrice, masterCategoryId, …}` |
| GET | `api.taling.me/studio/talent/category` | 200 | `data[{id, name, cateMain[{id, parentId, name, cateSub[{id, name, category}]}]}]` |

**숨고(NW-SG-01)** — 모두 200, 응답 본문 미확보

`/v2/user/{userId}/profile?role`, `/v2/user/{userId}/services`, `/v2/providers/{userId}/profiles/warnings`, `/v2/user/{userId}/force-auth-services`, `/v3/providers/me/license-requirements`, `/v2/users/my/portfolios?size`, `/v1/system/settings`

**프람피(NW-PP-01·02)**

| 메서드 | URL | 상태 | 응답 구조 |
| --- | --- | --- | --- |
| GET | `/partners/profile/me/{section}/` 10개 | 200 | HTML. 저장은 같은 URL로 폼 POST |
| GET | `/partners/service/레슨/` | 200 | `[{name, code, type:"category"}]` 6개 |
| GET | `/partners/service/레슨/음악/` | 200 | `[{name, code, type:"service"}]` 36개. 보컬 레슨 `code: "보컬-레슨"` |

**힙합플레이야(NW-HP-01)**: 목록 화면에 업무 관련 XHR 없음. `GET /g2/bbs/write.php?bo_table=advertise`(HTML, 폼 POST multipart, 필드 이름 29개). 스크립트에서 확인한 요청 경로(실행 안 함): `POST ./write_update.php`(등록), `POST /g2/module/ajax/autosave_delete.php`, `POST /g2/module/ajax/write_call_series.php`.

**힙합LE(NW-LE-01)**: 목록 화면에 업무 관련 XHR 없음. 쓰기 HTML(폼 POST `action=/`, `mid=market`). 입력 검사 스크립트의 등록 act는 `procBoardInsertDocument`. 편집기 스크립트의 자동 저장 요청은 `editor.procEditorSaveDoc`(실행 안 함).

## 2. 관측 사실

### 크몽 · 서비스 편집 폼 정의 (서버 응답)

아래 규칙은 **서버가 편집 화면에 내려준 폼 정의의 validation 값**이다. 화면 안내와는 출처가 다르다. 저장·제출 때 서버가 같은 규칙으로 거부하는지는 미확인이다. 관측 카테고리는 보컬 레슨(15/1507/150701)이다.

| 모듈(type) | 항목 | 필수 | 길이 | 개수 | 비고 |
| --- | --- | --- | --- | --- | --- |
| TITLE | 제목 | ● | 10~30 | | |
| CATEGORY | 카테고리 | ● | | | root·sub·third 카테고리 ID |
| DESCRIPTION | 서비스 설명 | ● | 100~20,000 | | |
| METADATA | 모집 형태 | ● | | 최대 999 | 개인레슨·그룹교육·기업강의 |
| MAIN_GALLERY | 메인 이미지 | ● | | 1~4 | |
| IMAGE_GALLERY | 상세 이미지 | | | 0~9 | |
| VIDEO_GALLERY | 동영상 | | | 0~6 | 기존 조사표에 없음 |
| DESCRIPTION_PROGRESS | 서비스 제공 절차 | ● | 50~20,000 | | |
| DESCRIPTION_PREPARATION | 의뢰인 준비사항 | ● | 50~20,000 | | |
| GIG_PLACE | 지역 | ● | | 최대 5 | |
| PACKAGE_OPTION_GROUP | 가격 | ● | | | 아래 표 |
| REVISION | 수정·재진행 안내 | ● | 20~20,000 | | 기존 조사표에 없음 |
| SEARCH_KEYWORD | 검색 키워드 | | 키워드당 ~20 | 0~5 | |
| FAQ | 자주 묻는 질문 | | ~255 | 최대 50 | |
| GIG_INSTRUCTION | 작업 전 요청사항 | | ~255 | | |
| SUMMARY_RECOMMEND·ACQUIRE·READY | 요약 3종 | | 1~50 | 각 1~4 | 기존 조사표에 없음 |
| CURRICULUM | 커리큘럼 | | 20~500 | 최대 20 | 기존 조사표에 없음 |
| TIMETABLE | 시간표 | | | | 제약 없음(null). 기존 조사표에 없음 |

"기존 조사표에 없음"으로 표시한 항목은 화면의 접힌 '추가 정보' 영역에 있을 수 있다. 화면에서 다시 대조해야 한다.

**가격 패키지 항목** (packageType 관측값 PACKAGE)

| 항목 | 입력 타입 | 필수 | 범위 | 단위·증감 |
| --- | --- | --- | --- | --- |
| 제목 | TEXT | ● | 1~20자 | |
| 설명 | TEXT | ● | 1~60자 | |
| 금액(VAT 포함) | PRICE | ● | 5,000~99,900,000 | 1,000원 단위 |
| 작업 기간 | DROPDOWN | ● | 1~90 | 일 |
| 수정 횟수 | DROPDOWN | ● | 0~15 | 회 |
| 1회당 레슨시간 | DROPDOWN | ● | 30~540 | 분, 15분 단위 |
| 레슨 횟수 | DROPDOWN | ● | 1~50 | 회 |
| 준비물 제공 포함 | CHECKBOX | | 1~30 | 세트 |
| 강의실 제공 포함 | CHECKBOX | | 1~30 | 시간 |

추가 옵션: 빠른 작업(1~90일), 추가 수정(0~15회), 레슨 시간 추가(30~540분, 15분 단위), 레슨 횟수 추가(1~50회), 준비물 제공 비용 추가(1~30세트), 강의실 제공 추가(1~30시간), 맞춤 옵션(범위 없음).

**폼 조건**: 금지 키워드 목록을 제목·설명·검색 키워드별로 서버에서 따로 받는다(관측 카테고리 기준 17·9·6개). 경고 문구는 "제한된 키워드입니다."이다.

**기존 조사표의 미확인 항목 중 이번에 해소된 것**: 패키지 금액의 허용 범위와 단위, 작업 기간·수정 횟수·레슨시간·레슨 횟수의 전체 범위, 모집 형태 선택지. 출처는 "서버 응답(폼 정의)"이고 서버의 실제 집행은 여전히 미확인이다.

### 크몽 · 업무

| 업무 | 관측 결과 | 완료 조건 |
| --- | --- | --- |
| 등록 | 제출 한도(하루 5건, 보유 100건)와 상태 코드 6종을 확인. 제출 요청 자체는 미관측 | 미확인. 제출 후 WAITING 상태가 되는지 미관측 |
| 수정 | 편집 진입 시 draft·status·authentication·금지어·카테고리·지역 요청. 저장 요청 미관측 | 미확인 |
| 조회 | 목록 화면에서 상태별 개수 API. 목록 항목 API는 미관측 | 미확인 |
| 삭제 | 미조사 | — |

### 탈잉

- 클래스 편집의 모든 탭이 `GET /studio/talent/{id}` 한 번의 응답을 쓴다. 탭을 옮겨도 추가 요청이 없다.
- 응답 필드와 입력 화면의 대응은 **추정**이다. 저장 요청을 보기 전까지 확정하지 않는다: `time`=1회당 클래스 시간, `totalTimes`=총 클래스 횟수, `minPerson`·`maxPerson`=그룹 인원, `priceDisplayUnit`=가격 표시 단위(관측값 MONTH).
- 보컬 카테고리 경로: 45 취미·문화 > 207 보컬·작곡작사·악기 > 481 보컬·작곡작사·악기.
- 업무: 조회는 목록 GET 200(본문 미확보), 수정은 진입 GET 2건(저장 미관측), 등록은 미관측(클래스 만들기에 들어가지 않음), 삭제는 미조사.

### 숨고

- 프로필 화면에 들어가면 프로필·서비스·경고·인증 필요 서비스·자격 요건 GET이 나간다. '내 소개 편집' 창은 추가 요청 없이 열린다.
- 응답 본문은 미확보다. 브라우저에서 다시 요청하면 실패한다.
- 서비스 추가 화면은 이번에 진입 경로를 찾지 못해 미관측이다.

### 프람피

- 서버 렌더링 방식이다. 프로필 하위 화면은 화면마다 같은 URL로 폼 POST해서 저장하는 구조다(폼 method·action 확인, 실제 전송은 미관측).
- 레슨 분야 선택지는 서버 JSON으로 받는다. 카테고리를 바꾸면 `GET /partners/service/레슨/{카테고리}/`가 나가고, 그 응답으로 체크박스가 그려진다. 보컬 레슨의 식별값은 `보컬-레슨`이다.

### 힙합플레이야 · 힙합LE

- 두 곳 모두 별도 API가 없다. 등록은 HTML 폼 POST 방식이다(힙합플레이야 `write_update.php`, 힙합LE `procBoardInsertDocument`). 이번 조사에서 실행하지는 않았다.
- 레슨 관련 데이터(가격·지역 등)를 따로 주고받는 요청은 없다. 기존 HTML 관측 결과와 일치한다.

## 3. 공백

- **저장·임시저장·제출·삭제 요청**: 7개 플랫폼 모두. 실제 실행이 필요해 R01 승인 전까지 미관측.
- **탈잉 목록·숨고 응답 본문**: 쿠키 외 인증 헤더를 쓰는 방식이라 다시 요청할 수 없음. 토큰은 다루지 않음.
- **크몽 서비스 목록 항목 API**: 별도 요청이 관측되지 않음(서버 렌더링 추정).
- **숨고 서비스 추가 화면**: 진입 경로 미확인.
- **뮬**: 약관상 자동 수집 제한으로 제외.
- **원본 보존**: HAR 파일과 응답 원문은 개인정보·인증값 때문에 저장하지 않음. 기준의 근거 완전성(다른 검토자의 독립 확인)을 채우려면 허용된 보관 위치를 정해야 함.
