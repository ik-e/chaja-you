# R05 크몽 레슨 등록·관리 주요 경로 클릭 실측 (스크린샷)

- 작성: R05 · 실측일: 2026-12-14 · 방법: 로그인된 기존 전문가 계정으로 크롬에서 버튼을 하나씩 직접 눌러 보고, 누르기 전·후 화면을 찍음
- 기록 단위: **출발 URL → 누른 것(빨간 테두리) → 도착 URL**. 각 단계마다 `누르기 전`(누를 곳에 빨간 테두리) / `누른 뒤` 스크린샷 1쌍
- 범위: 크몽 전체 버튼 전수 조사가 아니라, **레슨 등록·관리에 쓰이는 주요 경로**만 골라 눌러 봄. 화면에는 이 문서에 없는 버튼(서비스 카드·검색어·바닥글·저장/삭제 버튼 등)이 더 있음
- 단계 수: 70단계(= 클릭 70번, 버튼 개수 아님), 스크린샷 140장 (`kmong-click-flow-20261214/` 폴더)
- 개인정보 처리: 닉네임·프로필 사진·서비스 번호는 화면에서 가리고 찍음(●●● / 흐림). 주소의 닉네임은 `@{닉네임}`, 서비스 번호는 `{id}`로 바꿔 적음. 이메일·전화·실명·계좌 칸은 흐림 또는 검은 상자로 가림
- 하지 않은 것: 임시 저장·제출·삭제·결제·충전·광고 신청·저장 버튼·스위치 변경·`감춰진 정보 보기`. 이런 버튼은 "어디에 있고 누르면 무엇이 일어난다고 화면에 적혀 있는지"만 기록

## 1. 한눈에 보기 (흐름도)

실선 = 같은 탭에서 이동, 점선 = 새 탭으로 열림. 둥근 상자 = 여러 화면에 공통으로 있는 메뉴(어느 화면에서 눌러도 같은 곳으로 감), 굵은 선(===) = 그 화면에 붙어 있는 공통 메뉴. 같은 화면 안에서 창·메뉴만 열리는 클릭은 표(2절)에만 있음.

```mermaid
flowchart LR
  N1["/"]
  N2["/seller/dashboard"]
  N3["/my-gigs"]
  N4["/my-gigs/new"]
  N5["/my-gigs/edit/{id}"]
  N6["/support/expert-center/posts/754"]
  N7["/seller/message-reaction-settings/auto-messages"]
  N8["/seller/kmong-ads/ROOKIE"]
  N9["/seller/click-up"]
  N10["/support/expert-center/posts/583"]
  N11["/@{닉네임}"]
  N12(["마이크몽 왼쪽 메뉴 (공통)"])
  N13["/seller/order-list"]
  N14["/seller/proposals"]
  N15["/seller/schedule"]
  N16["/seller/portfolios"]
  N17["/seller/profits_history"]
  N18["/seller/bizmoney"]
  N19["/seller/membership/products"]
  N20["/seller/my-grade"]
  N21["/seller/message-reaction-settings"]
  N22["/my_profile"]
  N23(["계정 설정 왼쪽 목록 (공통)"])
  N24["/my_profile/mail_settings"]
  N25["/my_profile/security"]
  N26["/my_profile/change_password"]
  N27["/my_profile/leave"]
  N28["/my_profile/seller/settings"]
  N29["/my_profile/seller/certifications"]
  N30["/support/expert-center"]
  N31(["맨 위 머리글 아이콘 (공통)"])
  N32["/buyer/order-list"]
  N33["/my-bookmarks"]
  N34["/inboxes"]
  N1 -->|"S02 마이크몽"| N2
  N2 -->|"S03 서비스 등록·편집"| N3
  N3 -->|"S09 서비스 등록하기"| N4
  N3 -->|"S18 최근 임시저장 배너"| N5
  N5 -.->|"S28 가이드 보기"| N6
  N5 -->|"S29 kmong 로고"| N1
  N1 -.->|"S31 내 서비스 등록하기"| N3
  N1 -.->|"S32 자동응답 메시지 설정하기"| N7
  N1 -.->|"S35 루키 광고"| N8
  N1 -.->|"S36 클릭업 광고"| N9
  N1 -.->|"S38 전문가 이용가이드 보기"| N10
  N1 -->|"S41 프로필 관리"| N11
  N12 -->|"S47 판매 관리"| N13
  N12 -->|"S48 보낸 제안"| N14
  N12 -->|"S49 일정 관리"| N15
  N12 -->|"S51 포트폴리오"| N16
  N12 -->|"S52 수익금·정산"| N17
  N12 -->|"S53 광고 신청·관리"| N9
  N12 -->|"S54 비즈머니"| N18
  N12 -->|"S55 구독 관리"| N19
  N12 -->|"S56 전문가 등급"| N20
  N12 -->|"S57 전문가 응답 관리"| N21
  N12 -.->|"S58 계정 설정"| N22
  N23 -->|"S59 알림 설정"| N24
  N23 -->|"S60 보안 설정"| N25
  N23 -->|"S61 비밀번호 변경"| N26
  N23 -->|"S62 회원 탈퇴"| N27
  N23 -->|"S63 전문가 정보"| N28
  N23 -->|"S64 인증 정보"| N29
  N12 -.->|"S65 전문가 센터"| N30
  N31 -->|"S66 주문 관리"| N32
  N31 -->|"S68 찜(하트)"| N33
  N31 -->|"S69 메시지(말풍선)"| N34
  N2 === N12
  N22 === N23
  N2 === N31
```

## 2. 전체 표

| 단계 | 출발 URL | 누른 것 | 도착 URL | 결과 |
|---|---|---|---|---|
| [S01](#s01) | `https://kmong.com/` | 헤더 오른쪽 프로필 아이콘에 마우스 올리기(hover) | `https://kmong.com/` | 계정 메뉴 펼침: 마이크몽(/seller/dashboard) · 프로필 관리(/@{닉네임}) · 내 정보 관리(하위 메뉴) · 고객센터(/support/customer-center) · 전문가센터 · 비즈계정 신청(/kmongbiz/create) · 로그아웃 |
| [S02](#s02) | `https://kmong.com/` | 계정 메뉴에서 '마이크몽' 클릭 | `https://kmong.com/seller/dashboard` | 전문가 홈(내 현황) 표시. 왼쪽 메뉴: 내 현황·판매 관리·보낸 제안·일정 관리·서비스 등록·편집(/my-gigs)·포트폴리오·수익금·정산·광고 신청·관리·비즈머니·구독 관리·전문가 등급·전문가 응답 관리·계정 설정(/my_profile)·전문가 센터. 프로필 완성도 50%, 전문가 모드 켜짐, 지금 해야할 일 67% |
| [S03](#s03) | `https://kmong.com/seller/dashboard` | 왼쪽 메뉴 '서비스 등록 · 편집' 클릭 | `https://kmong.com/my-gigs` | '내 서비스' 목록. 등록한 서비스 0/100(하루 5개 제출 가능 안내), '서비스 등록하기' 버튼, '최근 임시저장 내역을 불러와 이어서 작성' 배너(2026.12.10 10:41), 상태 탭 전체 3·승인 전 3·판매중 0·비승인 0·판매 중지 0, 각 서비스 행에 '편집하기'와 더보기(⋮) |
| [S04](#s04) | `https://kmong.com/my-gigs` | 상태 탭 '승인 전 3' 클릭 | `https://kmong.com/my-gigs?statusType=WAITING` | 같은 화면에서 목록만 승인 전 3건으로 필터, URL에 statusType=WAITING 추가 |
| [S05](#s05) | `https://kmong.com/my-gigs?statusType=WAITING` | 상태 탭 '판매중 0' 클릭 | `https://kmong.com/my-gigs?statusType=SELLING` | 목록 비어 있음: '판매 중인 서비스가 없습니다' |
| [S06](#s06) | `https://kmong.com/my-gigs?statusType=SELLING` | 상태 탭 '비승인 0' 클릭 | `https://kmong.com/my-gigs?statusType=REJECTED` | 목록 비어 있음: '비승인 서비스가 없습니다' |
| [S07](#s07) | `https://kmong.com/my-gigs?statusType=REJECTED` | 상태 탭 '판매 중지 0' 클릭 | `https://kmong.com/my-gigs?statusType=SUSPEND` | 목록 비어 있음: '판매 중지된 서비스가 없습니다' |
| [S08](#s08) | `https://kmong.com/my-gigs?statusType=SUSPEND` | 상태 탭 '전체 3' 클릭 | `https://kmong.com/my-gigs?statusType=ALL` | 전체 3건 목록 복귀(모두 '승인 전', 각 행에 편집하기·더보기) |
| [S09](#s09) | `https://kmong.com/my-gigs?statusType=ALL` | 오른쪽 위 '서비스 등록하기' 버튼 클릭 | `https://kmong.com/my-gigs/new` | 신규 등록 1단계 '어떤 카테고리의 서비스를 등록하시나요?': 제목*(0/30, 최소 10자, 특수문자 : + - # / . ( ) 만), 카테고리*(1차·2차), '다음' 버튼. 상단 헤더는 로고와 '빠른 등록을 위한 가이드 보기'만 있음 |
| [S10](#s10) | `https://kmong.com/my-gigs/new` | 제목·카테고리를 비운 채 '다음' 클릭 | `https://kmong.com/my-gigs/new` | 이동 없음(같은 URL). 제목칸 빨간 테두리 + '× 최소 10자 이상 입력해 주세요'(특수문자 규칙은 ✓), 카테고리 빨간 테두리 + '1차 카테고리를 선택해주세요' |
| [S11](#s11) | `https://kmong.com/my-gigs/new` | '1차 카테고리' 선택 상자 클릭 | `https://kmong.com/my-gigs/new` | 같은 화면에서 1차 카테고리 목록 18개 펼침: 디자인·IT·프로그래밍·영상·사진·음향·마케팅·번역·통역·문서·글쓰기·창업·사업·취업·입시·전자책·운세·직무역량 레슨·주문제작·세무·법무·노무·취미 레슨·생활서비스·심리상담·투잡·노하우·자료·템플릿. 2차 카테고리는 비활성 |
| [S12](#s12) | `https://kmong.com/my-gigs/new` | 1차 카테고리 목록에서 '취미 레슨' 클릭 | `https://kmong.com/my-gigs/new` | 1차 카테고리=취미 레슨으로 표시, 오류 문구 사라짐, 2차 카테고리 선택 상자 활성화(저장 없음) |
| [S13](#s13) | `https://kmong.com/my-gigs/new` | '2차 카테고리' 선택 상자 클릭 | `https://kmong.com/my-gigs/new` | 취미 레슨의 2차 목록 16개 펼침: 뷰티·패션·헬스·PT·식단·골프·요가·필라테스·스포츠·액티비티·게임·댄스·보컬·랩·미술·드로잉·글쓰기·공예·DIY·타로·사주·연기·기타 취미·악기·미디·작곡·편곡 레슨 |
| [S14](#s14) | `https://kmong.com/my-gigs/new` | 2차 목록에서 '보컬·랩 레슨' 클릭 | `https://kmong.com/my-gigs/new` | 2차=보컬·랩 레슨 표시, 3차 카테고리 선택 상자가 새로 나타남(조건부 표시) |
| [S15](#s15) | `https://kmong.com/my-gigs/new` | '3차 카테고리' 선택 상자 클릭 | `https://kmong.com/my-gigs/new` | 3차 목록 2개: 보컬 레슨 · 랩 레슨 |
| [S16](#s16) | `https://kmong.com/my-gigs/new` | 3차 목록에서 '보컬 레슨' 클릭 | `https://kmong.com/my-gigs/new` | 카테고리 취미 레슨 > 보컬·랩 레슨 > 보컬 레슨 완성. 제목은 비워 둠. 다음 단계(제목 10자 이상 + '다음')는 새 서비스 초안이 생길 수 있어 누르지 않음 |
| [S17](#s17) | `https://kmong.com/my-gigs` | 첫 번째 서비스(승인 전·임시 저장 12/10) 행의 더보기(⋮) 버튼 클릭 | `https://kmong.com/my-gigs` | 같은 화면에 작은 메뉴가 열림: '삭제' 1개뿐. '삭제'는 되돌릴 수 없어 누르지 않음(확인 창 여부·삭제 후 결과 미확인) |
| [S18](#s18) | `https://kmong.com/my-gigs` | '최근 임시저장 내역을 불러와 이어서 작성해 보세요' 배너(오른쪽 날짜 2026.12.10 10:41 →) 클릭 | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 가장 최근 임시 저장 서비스의 편집 화면으로 이동. 제목·카테고리(취미 레슨>보컬·랩 레슨>보컬 레슨)·왼쪽 목차(상세 정보/가격 정보/판매 핵심 정보/추가 정보)·하단 고정 버튼(임시 저장하기/제출하기) 표시. 쿼리값 15/1507/150701은 카테고리 번호 |
| [S19](#s19) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 왼쪽 목차 '가격 정보' 클릭 | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 주소 변화 없음. 화면이 '가격 정보' 영역으로 스크롤됨: 기본 가격 STANDARD/DELUXE/PREMIUM 3단(제목 0/20, 설명 0/60), '패키지로 설정' 스위치(켜짐) |
| [S20](#s20) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 왼쪽 목차 '판매 핵심 정보' 클릭 | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 주소 변화 없음. 가격 정보 끝(레슨 시간·레슨 횟수·준비물 제공 비용·강의실 제공·맞춤 옵션 '+ 추가')과 접힌 '판매 핵심 정보'·'추가 정보' 카드가 보이는 위치로 스크롤. 카드는 접힌 상태 그대로 |
| [S21](#s21) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 접힌 '판매 핵심 정보' 카드의 펼침(∨) 클릭 | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 주소 변화 없음. 카드가 펼쳐짐: 검색 키워드(0/5, 키워드 0/20, 엔터로 등록, 특수문자 < ` 불가) · 자주 묻는 질문(0/50, '+ 추가') · 작업 전 요청사항('+ 추가') |
| [S22](#s22) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 상세 정보 > 주요 특징의 '모집 형태' 선택 상자 클릭(열어 보기만 함) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 검색창이 있는 목록 3개: 개인레슨 · 그룹교육 · 기업강의. 아무것도 고르지 않고 Esc로 닫음 |
| [S23](#s23) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 서비스 설명 오른쪽 '취소 및 환불 규정 >' 클릭 | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 주소 변화 없음. 오른쪽에 작은 안내 창이 열림: '서비스 등록 시 취소 및 환불 규정이 자동으로 적용돼요' + 기본 규정/참고 사항. X로 닫음 |
| [S24](#s24) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 카테고리 옆 '변경하기' 클릭 | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 주소 변화 없음. 확인 창: '다른 카테고리로 변경하시겠어요? 지금까지 작성한 내용은 임시저장돼요. 하지만 일부 항목은 다시 입력해야 해요.' 버튼 [아니요] [저장 후 변경하기]. '저장 후 변경하기'는 실제 임시 저장이 일어나므로 누르지 않음 |
| [S25](#s25) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 카테고리 변경 확인 창에서 '아니요' 클릭 | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 창이 닫히고 편집 화면 그대로. 저장 없음 |
| [S26](#s26) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 서비스 제목 옆 '✎ 편집' 클릭 | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 주소 변화 없음. '제목' 창: 현재 제목 입력칸(22/30), 최소 10자·허용 특수문자 안내, 버튼 [취소] [변경하기]. '취소'로 닫음(S27) |
| [S27](#s27) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | '제목' 창에서 '취소' 클릭 | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 창이 닫히고 제목 그대로. 저장 없음 |
| [S28](#s28) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 오른쪽 위 '빠른 등록을 위한 가이드 보기 ↗' 클릭 | `https://kmong.com/support/expert-center/posts/754 (새 탭)` | 새 탭에 전문가센터 글 '용역 서비스 등록 가이드'가 열림. 원래 편집 탭은 그대로 남음. 새 탭은 확인 후 닫음 |
| [S29](#s29) | `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` | 왼쪽 위 'kmong' 로고 클릭 | `https://kmong.com/` | 크몽 첫 화면으로 이동. 편집 화면에서 아무것도 바꾸지 않아 '나가시겠어요?' 류 확인 창은 뜨지 않음 |
| [S30](#s30) | `https://kmong.com/` | 오른쪽 아래 떠 있는 '전문가로 시작하기 ∨' 버튼 클릭 | `https://kmong.com/` | 주소 변화 없음. 안내 창이 열림: '●●●님! 지금 첫 판매를 시작해 보세요' · 전문가 이용가이드 보기 · 진행률 40% · 전문가 프로필 등록하기(완료) · 전문가 인증하기(완료) · 내 서비스 등록하기 > · 자동응답 메시지 설정하기 > · 빠르게 첫 판매 만들기 >(지원금 최대 2만 5천원 지급) · 나중에 할게요 |
| [S31](#s31) | `https://kmong.com/ (안내 창)` | 안내 창의 '내 서비스 등록하기 >' 클릭 | `https://kmong.com/my-gigs (새 탭)` | 새 탭에 '내 서비스' 목록 화면이 열림(신규 등록 화면이 아니라 목록). 원래 탭은 첫 화면·안내 창 그대로 |
| [S32](#s32) | `https://kmong.com/ (안내 창)` | 안내 창의 '자동응답 메시지 설정하기 >' 클릭 | `https://kmong.com/seller/message-reaction-settings/auto-messages (새 탭)` | 새 탭에 '자동 응답 관리' 화면: '반복되는 문의는 자동응답으로 관리해보세요' + [자동응답 등록하기] |
| [S33](#s33) | `https://kmong.com/seller/message-reaction-settings/auto-messages` | '자동응답 등록하기' 클릭 | `https://kmong.com/seller/message-reaction-settings/auto-messages` | 주소 변화 없음. 같은 화면에 입력 칸이 펼쳐짐: 노출 스위치(OFF), 부적절 내용 경고, 질문(이모지 선택+0/25), 답변(0/600), [등록하기]. 입력·등록하지 않음 |
| [S34](#s34) | `https://kmong.com/ (안내 창)` | 안내 창의 '빠르게 첫 판매 만들기 >' 클릭 | `https://kmong.com/` | 주소 변화 없음, 새 탭 없음. 안내 창 내용이 광고 선택으로 바뀜: '< 뒤로' · 하루 평균 노출 54배·클릭율 59배 · 비즈머니 1만원 무료 지급 · 루키 광고(49,000원/2주, 1만 5천원 할인) > · 클릭업 광고(100원~/1회 클릭) > |
| [S35](#s35) | `https://kmong.com/ (안내 창-광고 선택)` | '루키 광고 >' 카드 클릭 | `https://kmong.com/seller/kmong-ads/ROOKIE (새 탭)` | 새 탭에 '광고 신청 > 루키' 화면: 단계 표시(광고 선택→결제→완료), 2주일 광고 비용 49,000원, 사용 가능한 비즈머니 0원, 신청 조건(최초 승인 후 60일 이내 서비스). '루키 광고 신청하기'는 결제 단계라 누르지 않음 |
| [S36](#s36) | `https://kmong.com/ (안내 창-광고 선택)` | '클릭업 광고 >' 카드 클릭 | `https://kmong.com/seller/click-up (새 탭)` | 새 탭에 '클릭업' 화면: CPC 광고 설명, 내 비즈머니 0원 [충전하기], 광고 소개·자주 묻는 질문 >, 광고 신청하기, 상품·결제 안내. 충전·신청은 누르지 않음 |
| [S37](#s37) | `https://kmong.com/ (안내 창-광고 선택)` | '< 뒤로' 클릭 | `https://kmong.com/` | 안내 창이 처음 목록(진행률 40%, 할 일 5개)으로 돌아감 |
| [S38](#s38) | `https://kmong.com/ (안내 창)` | 안내 창의 '전문가 이용가이드 보기' 밑줄 링크 클릭 | `https://kmong.com/support/expert-center/posts/583 (새 탭)` | 새 탭에 전문가센터 공지 '[서비스 소개] 크몽 이용가이드: 전문가 편' |
| [S39](#s39) | `https://kmong.com/` | 오른쪽 위 프로필 사진에 마우스 올림 → 계정 메뉴 | `https://kmong.com/` | 계정 메뉴 7개: 마이크몽(/seller/dashboard) · 프로필 관리(/@{닉네임}) · 내 정보 관리 > · 고객센터(/support/customer-center) · 전문가센터 · 비즈계정 신청(/kmongbiz/create) · 로그아웃 |
| [S40](#s40) | `https://kmong.com/ (계정 메뉴)` | '내 정보 관리 >' 클릭·마우스 올림 | `https://kmong.com/` | **[미확인]** 하위 메뉴가 화면에 나타나지 않음(자동 조작으로 3회 시도). 하위 항목과 도착 주소는 미확인 |
| [S41](#s41) | `https://kmong.com/ (계정 메뉴)` | '프로필 관리' 클릭 | `https://kmong.com/@{닉네임}` | 내 공개 프로필 화면: 닉네임 옆 [편집], 사진 연필, 활동 정보(+ 활동 정보 편집, 총 작업 수·만족도·지역·연락 가능 시간·평균 응답 시간), 소개(필수, + 편집), 포트폴리오, 개인 이력/회사 정보 탭 |
| [S42](#s42) | `https://kmong.com/@{닉네임}` | 활동 정보의 '+ 활동 정보 편집' 클릭 | `https://kmong.com/@{닉네임}` | 주소 변화 없음. '활동 지역' 창: 지역 선택 상자(현재값 표시), [취소] [저장(바꾸기 전엔 비활성)]. '취소'로 닫음 |
| [S43](#s43) | `https://kmong.com/@{닉네임}` | 소개의 '+ 편집' 클릭 | `https://kmong.com/@{닉네임}` | 주소 변화 없음. '소개' 창: 자기 소개 입력칸(0/255 기준, 현재 글자 수 표시), [취소] [저장]. 입력값은 흐림 처리. '취소'로 닫음 |
| [S44](#s44) | `https://kmong.com/@{닉네임}` | 닉네임 옆 '편집' 클릭 | `https://kmong.com/@{닉네임}` | 주소 변화 없음. '닉네임' 창: 입력칸(최대 17자), 규칙 3개(변경 후 30일 제한·진행 중 거래 있으면 불가·한글/영문/숫자만, 이메일 아이디와 같은 문자열 불가), [취소] [저장(비활성)]. 입력값은 흐림 처리. '취소'로 닫음 |
| [S45](#s45) | `https://kmong.com/@{닉네임}` | 이력 카드의 '회사 정보' 탭 클릭 | `https://kmong.com/@{닉네임}` | 주소 변화 없음. 카드가 '회사 정보'(회사명·설립연도·인원 수 예시, + 회사 정보로 전문성을 명확히 보여줄 수 있어요)로 바뀜. 안내문 '활동 형태에 맞는 유형을 선택해 주세요. 선택한 유형에 따라 표시되는 정보가 달라져요' → 프로필 유형 설정일 수 있어 바로 '개인 이력'으로 되돌림 |
| [S46](#s46) | `https://kmong.com/@{닉네임}` | '개인 이력' 탭 다시 클릭 후 새로고침해 원래 상태 확인 | `https://kmong.com/@{닉네임}` | 새로고침 후에도 '개인 이력'이 선택된 상태(경력 사항 '+ 총 경력 입력', 상세 경력 예시). 원래 상태로 돌아온 것 확인. 탭 클릭 자체가 서버에 저장되는지는 미확인 |
| [S47](#s47) | `https://kmong.com/seller/dashboard` | 왼쪽 메뉴 '판매 관리' 클릭 | `https://kmong.com/seller/order-list` | '판매 관리' 화면: 진행중/작업물 발송/취소·문제 해결 0건, 수정 요청·발송 지연·거래 완료·주문 취소, 상태·기간·닉네임 검색, 정렬 4종, 세금계산서 신청, 엑셀 다운로드. 왼쪽 아래 '엔터프라이즈 전문가 등록하기' 배너 |
| [S48](#s48) | `https://kmong.com/seller/order-list` | 왼쪽 메뉴 '보낸 제안' 클릭 | `https://kmong.com/seller/proposals?filter=ALL&meetingStatus=ALL` | '보낸 제안' 화면: 오늘 보낼 수 있는 제안 5개, 제안 전체/미팅 전체 필터, 응답 대기중 체크, '프로젝트에 제안한 내역이 없습니다' |
| [S49](#s49) | `https://kmong.com/seller/proposals?filter=ALL&meetingStatus=ALL` | 왼쪽 메뉴 '일정 관리' 클릭 | `https://kmong.com/seller/schedule` | '일정 관리' 화면 + 첫 방문 안내 창('거래와 개인 일정 모두 크몽에서 쉽게 관리해 보세요!', 크몽 일정/개인 일정 카드, 넘김 4장). 뒤 화면: 일정 등록하기, 목록/주간/월간 보기, 크몽 일정·개인 일정 등록하기 |
| [S50](#s50) | `https://kmong.com/seller/schedule` | 안내 창 오른쪽 위 X 클릭 → 왼쪽 메뉴 '포트폴리오'에 표시 | `https://kmong.com/seller/schedule` | 안내 창이 닫히고 일정 관리 본 화면이 보임. 왼쪽 메뉴 아래쪽(광고 신청·관리 >, 비즈머니, 구독 관리, 전문가 등급, 전문가 응답 관리 >)이 보이는 위치 |
| [S51](#s51) | `https://kmong.com/seller/schedule` | 왼쪽 메뉴 '포트폴리오' 클릭 | `https://kmong.com/seller/portfolios` | '포트폴리오' 화면: 빈 상태 + [포트폴리오 등록하기] |
| [S52](#s52) | `https://kmong.com/seller/portfolios` | 왼쪽 메뉴 '수익금 · 정산' 클릭 | `https://kmong.com/seller/profits_history` | '수익관리' 화면(다른 디자인의 예전 화면, 왼쪽 메뉴가 안에서 스크롤됨): 출금 가능/예정/출금 완료 수익금 0원, 수익금 기준/판매금액 기준, 일별/월별 그래프, 수익금 내역·출금 내역·월별 수수료·세금계산서 탭 |
| [S53](#s53) | `https://kmong.com/seller/profits_history` | 왼쪽 메뉴 '광고 신청 · 관리' 클릭 | `https://kmong.com/seller/click-up` | '클릭업' 광고 화면(S36과 같은 화면): 내 비즈머니 0원 [충전하기], 광고 소개·자주 묻는 질문 >, 예시 지표(노출 수·클릭 수·평균 클릭 비용·총 비용), [광고 신청하기] |
| [S54](#s54) | `https://kmong.com/seller/click-up` | 왼쪽 메뉴 '비즈머니' 클릭 | `https://kmong.com/seller/bizmoney` | '비즈머니' 화면: 총/적립/충전 비즈머니 0원, [환불(비활성)] [충전], 비즈머니 일별 내역 / 충전·취소 환불 내역 탭, 월 선택, 비즈머니 안내 |
| [S55](#s55) | `https://kmong.com/seller/bizmoney` | 왼쪽 메뉴 '구독 관리' 클릭 | `https://kmong.com/seller/membership/products` | /seller/membership 이 /seller/membership/products 로 바뀌어 열림. '전문가 부스트' 소개 화면(왼쪽 메뉴 없음): 매출 성장을 위한 데이터 분석 솔루션, [상품 구성 보기], 상위 그룹과 비교 예시 |
| [S56](#s56) | `https://kmong.com/seller/dashboard` | 왼쪽 메뉴 '전문가 등급' 클릭 (구독 관리 화면엔 왼쪽 메뉴가 없어 마이크몽으로 돌아와서 진행) | `https://kmong.com/seller/my-grade` | '전문가 등급' 화면: 12월 등급 NEW, 내 현황(누적 판매·금액·활성화·만족도·메시지 응답률·작업일 준수율·거래 성공률), 승급 조건 >, 전문가 등급 소개 >, 자주 묻는 질문 |
| [S57](#s57) | `https://kmong.com/seller/my-grade` | 왼쪽 메뉴 '전문가 응답 관리 >' 클릭 | `https://kmong.com/seller/message-reaction-settings` | '활동 상태 설정' 화면: 휴가 모드 스위치, 지금 상담 가능 스위치, 자동응답(설정 바로가기 > + 스위치), 야간 방해 금지 설정(설정 바로가기 >). 스위치는 건드리지 않음 |
| [S58](#s58) | `https://kmong.com/seller/message-reaction-settings` | 왼쪽 메뉴 '계정 설정' 클릭 | `https://kmong.com/my_profile (새 탭)` | 새 탭에 '계정 설정 > 내 정보': 닉네임(수정), 이메일(감춰진 정보 보기), 연동된 계정, 휴대폰 본인인증(감춰진 정보 보기·재인증), 환불 계좌 정보. 입력값은 모두 흐림 처리, '감춰진 정보 보기'는 누르지 않음 |
| [S59](#s59) | `https://kmong.com/my_profile` | 계정 설정 왼쪽 목록 '알림 설정' 클릭 | `https://kmong.com/my_profile/mail_settings` | '알림 설정': 마케팅 혜택 알림(앱/SMS/이메일), 엔터프라이즈 알림 2종, 야간 방해 금지 설정. 스위치는 건드리지 않음 |
| [S60](#s60) | `https://kmong.com/my_profile/mail_settings` | '보안 설정' 클릭 | `https://kmong.com/my_profile/security` | '보안 설정': 2단계 인증 설정 스위치, 새로운 기기 인증 알림 발송 스위치, 인증 기기 목록 [기기 목록 보기] |
| [S61](#s61) | `https://kmong.com/my_profile/security` | '비밀번호 변경' 클릭 | `https://kmong.com/my_profile/change_password` | '비밀번호 변경': 현재 비밀번호, 변경할 비밀번호, 한번 더 입력, [변경하기]. 입력하지 않음 |
| [S62](#s62) | `https://kmong.com/my_profile/change_password` | '회원 탈퇴' 클릭(화면 보기만) | `https://kmong.com/my_profile/leave` | '회원 탈퇴': 떠나는 이유 7개(선택), 이메일 확인 입력, 주의 사항. 아무것도 고르거나 입력하지 않음 |
| [S63](#s63) | `https://kmong.com/my_profile/leave` | '전문가 정보 ∨' 클릭 | `https://kmong.com/my_profile/seller/settings` | 하위 메뉴(기본 정보 /my_profile/seller/settings, 인증 정보 /my_profile/seller/certifications)가 펼쳐지고 '기본 정보'가 열림: 전문가 등급(내 전문가 등급 확인 >), 프로필 완성도 50%(프로필 편집 >), 연락 가능한 번호·시간, 안심번호·공개 여부(각 수정). 번호는 흐림 처리 |
| [S64](#s64) | `https://kmong.com/my_profile/seller/settings` | '인증 정보' 클릭 | `https://kmong.com/my_profile/seller/certifications` | '전문가 정보(개인 전문가)': 실명·주민등록번호·수익금 출금 은행·출금 계좌 [확인], 사업자 인증하러 가기, 주의 사항. 값이 있는 칸은 흐림 + 이미지에서 검게 가림 |
| [S65](#s65) | `https://kmong.com/seller/message-reaction-settings` | 왼쪽 메뉴 '전문가 센터' 클릭 | `https://kmong.com/support/expert-center (새 탭)` | 새 탭에 '크몽 전문가센터' 첫 화면: 검색창, 추천 검색어(서비스 등록·정산·수수료·프로필·리뷰·광고), 전문가 필수 매뉴얼 STEP1~4 |
| [S66](#s66) | `https://kmong.com/seller/dashboard` | 맨 위 '주문 관리' 클릭 | `https://kmong.com/buyer/order-list` | 구매자 쪽 '구매 관리' 화면으로 바뀜(왼쪽 메뉴: 내 프로젝트·구매 관리·크몽 캐시·충전 >·쿠폰·결제 내역·계정 설정, 전문가 모드 스위치는 꺼진 모양). 진행중/작업물 도착/취소·문제 해결 0건. 마이크몽으로 다시 가면 전문가 모드는 켜진 상태 그대로였음 |
| [S67](#s67) | `https://kmong.com/buyer/order-list` | 맨 위 종 모양(알림) 아이콘 클릭 | `https://kmong.com/buyer/order-list` | 주소 변화 없음. 알림 창: 거래 알림 / 크몽 알림 탭, '놓친 알림 없이 모두 확인하셨어요!', 최근 30일 보관 안내 (전 단계 사진의 빨간 테두리는 오른쪽 아이콘 묶음 전체에 그려짐) |
| [S68](#s68) | `https://kmong.com/buyer/order-list` | 맨 위 하트(찜) 아이콘 클릭 | `https://kmong.com/my-bookmarks` | '나의 찜목록': 서비스 전체(0)·포트폴리오 전체(0), [찜하러 가기], 회원님 맞춤 추천 서비스(광고) |
| [S69](#s69) | `https://kmong.com/my-bookmarks` | 맨 위 말풍선(메시지) 아이콘 클릭 | `https://kmong.com/inboxes?inbox_group_id=&partner_id=` | '메시지' 화면(전체·안읽음·거래중·즐겨찾기 탭, '메시지가 없어요') + 첫 방문 안내 창 '메시지 리스트 탭을 사용해 빠르게 메시지를 확인해 보세요'(크몽이 만든 예시 화면), 오른쪽 아래 [메시지 설정 ∨] |
| [S70](#s70) | `https://kmong.com/seller/dashboard` | '지금 해야할 일 > 내 서비스 등록하기'의 [서비스 등록하기] 클릭 | `https://kmong.com/my-gigs (새 탭)` | 새 탭에 '내 서비스' 목록. 이름은 '서비스 등록하기'지만 신규 등록 화면(/my-gigs/new)이 아니라 목록으로 감. 원래 탭은 마이크몽 그대로 |

## 3. 단계별 스크린샷

### 3-1. 첫 화면 → 마이크몽 → 내 서비스 목록

<a id="s01"></a>
#### S01. 프로필 사진 hover

- 출발: `https://kmong.com/`
- 누른 것: 헤더 오른쪽 프로필 아이콘에 마우스 올리기(hover) — header a > img[alt=avatar]
- 도착: `https://kmong.com/`
- 결과: 계정 메뉴 펼침: 마이크몽(/seller/dashboard) · 프로필 관리(/@{닉네임}) · 내 정보 관리(하위 메뉴) · 고객센터(/support/customer-center) · 전문가센터 · 비즈계정 신청(/kmongbiz/create) · 로그아웃

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S01 누르기 전](kmong-click-flow-20261214/S01-1before.jpg) | ![S01 누른 뒤](kmong-click-flow-20261214/S01-2after.jpg) |

<a id="s02"></a>
#### S02. 마이크몽

- 출발: `https://kmong.com/`
- 누른 것: 계정 메뉴에서 '마이크몽' 클릭 — a[href='/seller/dashboard'] (텍스트: 마이크몽)
- 도착: `https://kmong.com/seller/dashboard`
- 결과: 전문가 홈(내 현황) 표시. 왼쪽 메뉴: 내 현황·판매 관리·보낸 제안·일정 관리·서비스 등록·편집(/my-gigs)·포트폴리오·수익금·정산·광고 신청·관리·비즈머니·구독 관리·전문가 등급·전문가 응답 관리·계정 설정(/my_profile)·전문가 센터. 프로필 완성도 50%, 전문가 모드 켜짐, 지금 해야할 일 67%

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S02 누르기 전](kmong-click-flow-20261214/S02-1before.jpg) | ![S02 누른 뒤](kmong-click-flow-20261214/S02-2after.jpg) |

<a id="s03"></a>
#### S03. 서비스 등록·편집

- 출발: `https://kmong.com/seller/dashboard`
- 누른 것: 왼쪽 메뉴 '서비스 등록 · 편집' 클릭 — a[href='/my-gigs'] (텍스트: 서비스 등록 · 편집)
- 도착: `https://kmong.com/my-gigs`
- 결과: '내 서비스' 목록. 등록한 서비스 0/100(하루 5개 제출 가능 안내), '서비스 등록하기' 버튼, '최근 임시저장 내역을 불러와 이어서 작성' 배너(2026.12.10 10:41), 상태 탭 전체 3·승인 전 3·판매중 0·비승인 0·판매 중지 0, 각 서비스 행에 '편집하기'와 더보기(⋮)

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S03 누르기 전](kmong-click-flow-20261214/S03-1before.jpg) | ![S03 누른 뒤](kmong-click-flow-20261214/S03-2after.jpg) |

<a id="s04"></a>
#### S04. 승인 전 탭

- 출발: `https://kmong.com/my-gigs`
- 누른 것: 상태 탭 '승인 전 3' 클릭 — 상태 탭 링크 (텍스트: 승인 전 3)
- 도착: `https://kmong.com/my-gigs?statusType=WAITING`
- 결과: 같은 화면에서 목록만 승인 전 3건으로 필터, URL에 statusType=WAITING 추가

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S04 누르기 전](kmong-click-flow-20261214/S04-1before.jpg) | ![S04 누른 뒤](kmong-click-flow-20261214/S04-2after.jpg) |

<a id="s05"></a>
#### S05. 판매중 탭

- 출발: `https://kmong.com/my-gigs?statusType=WAITING`
- 누른 것: 상태 탭 '판매중 0' 클릭 — 상태 탭 링크 (텍스트: 판매중 0)
- 도착: `https://kmong.com/my-gigs?statusType=SELLING`
- 결과: 목록 비어 있음: '판매 중인 서비스가 없습니다'

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S05 누르기 전](kmong-click-flow-20261214/S05-1before.jpg) | ![S05 누른 뒤](kmong-click-flow-20261214/S05-2after.jpg) |

<a id="s06"></a>
#### S06. 비승인 탭

- 출발: `https://kmong.com/my-gigs?statusType=SELLING`
- 누른 것: 상태 탭 '비승인 0' 클릭 — 상태 탭 링크 (텍스트: 비승인 0)
- 도착: `https://kmong.com/my-gigs?statusType=REJECTED`
- 결과: 목록 비어 있음: '비승인 서비스가 없습니다'

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S06 누르기 전](kmong-click-flow-20261214/S06-1before.jpg) | ![S06 누른 뒤](kmong-click-flow-20261214/S06-2after.jpg) |

<a id="s07"></a>
#### S07. 판매 중지 탭

- 출발: `https://kmong.com/my-gigs?statusType=REJECTED`
- 누른 것: 상태 탭 '판매 중지 0' 클릭 — 상태 탭 링크 (텍스트: 판매 중지 0)
- 도착: `https://kmong.com/my-gigs?statusType=SUSPEND`
- 결과: 목록 비어 있음: '판매 중지된 서비스가 없습니다'

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S07 누르기 전](kmong-click-flow-20261214/S07-1before.jpg) | ![S07 누른 뒤](kmong-click-flow-20261214/S07-2after.jpg) |

<a id="s08"></a>
#### S08. 전체 탭

- 출발: `https://kmong.com/my-gigs?statusType=SUSPEND`
- 누른 것: 상태 탭 '전체 3' 클릭 — 상태 탭 링크 (텍스트: 전체 3)
- 도착: `https://kmong.com/my-gigs?statusType=ALL`
- 결과: 전체 3건 목록 복귀(모두 '승인 전', 각 행에 편집하기·더보기)

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S08 누르기 전](kmong-click-flow-20261214/S08-1before.jpg) | ![S08 누른 뒤](kmong-click-flow-20261214/S08-2after.jpg) |

### 3-2. 새 서비스 등록 화면 (저장하지 않음)

<a id="s09"></a>
#### S09. 서비스 등록하기

- 출발: `https://kmong.com/my-gigs?statusType=ALL`
- 누른 것: 오른쪽 위 '서비스 등록하기' 버튼 클릭 — button (텍스트: 서비스 등록하기)
- 도착: `https://kmong.com/my-gigs/new`
- 결과: 신규 등록 1단계 '어떤 카테고리의 서비스를 등록하시나요?': 제목*(0/30, 최소 10자, 특수문자 : + - # / . ( ) 만), 카테고리*(1차·2차), '다음' 버튼. 상단 헤더는 로고와 '빠른 등록을 위한 가이드 보기'만 있음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S09 누르기 전](kmong-click-flow-20261214/S09-1before.jpg) | ![S09 누른 뒤](kmong-click-flow-20261214/S09-2after.jpg) |

<a id="s10"></a>
#### S10. 다음(빈칸)

- 출발: `https://kmong.com/my-gigs/new`
- 누른 것: 제목·카테고리를 비운 채 '다음' 클릭 — button (텍스트: 다음)
- 도착: `https://kmong.com/my-gigs/new`
- 결과: 이동 없음(같은 URL). 제목칸 빨간 테두리 + '× 최소 10자 이상 입력해 주세요'(특수문자 규칙은 ✓), 카테고리 빨간 테두리 + '1차 카테고리를 선택해주세요'

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S10 누르기 전](kmong-click-flow-20261214/S10-1before.jpg) | ![S10 누른 뒤](kmong-click-flow-20261214/S10-2after.jpg) |

<a id="s11"></a>
#### S11. 1차 카테고리 열기

- 출발: `https://kmong.com/my-gigs/new`
- 누른 것: '1차 카테고리' 선택 상자 클릭 — button (1차 카테고리*)
- 도착: `https://kmong.com/my-gigs/new`
- 결과: 같은 화면에서 1차 카테고리 목록 18개 펼침: 디자인·IT·프로그래밍·영상·사진·음향·마케팅·번역·통역·문서·글쓰기·창업·사업·취업·입시·전자책·운세·직무역량 레슨·주문제작·세무·법무·노무·취미 레슨·생활서비스·심리상담·투잡·노하우·자료·템플릿. 2차 카테고리는 비활성

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S11 누르기 전](kmong-click-flow-20261214/S11-1before.jpg) | ![S11 누른 뒤](kmong-click-flow-20261214/S11-2after.jpg) |

<a id="s12"></a>
#### S12. 취미 레슨 선택

- 출발: `https://kmong.com/my-gigs/new`
- 누른 것: 1차 카테고리 목록에서 '취미 레슨' 클릭 — 목록 항목 (텍스트: 취미 레슨)
- 도착: `https://kmong.com/my-gigs/new`
- 결과: 1차 카테고리=취미 레슨으로 표시, 오류 문구 사라짐, 2차 카테고리 선택 상자 활성화(저장 없음)

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S12 누르기 전](kmong-click-flow-20261214/S12-1before.jpg) | ![S12 누른 뒤](kmong-click-flow-20261214/S12-2after.jpg) |

<a id="s13"></a>
#### S13. 2차 카테고리 열기

- 출발: `https://kmong.com/my-gigs/new`
- 누른 것: '2차 카테고리' 선택 상자 클릭 — button (2차 카테고리*)
- 도착: `https://kmong.com/my-gigs/new`
- 결과: 취미 레슨의 2차 목록 16개 펼침: 뷰티·패션·헬스·PT·식단·골프·요가·필라테스·스포츠·액티비티·게임·댄스·보컬·랩·미술·드로잉·글쓰기·공예·DIY·타로·사주·연기·기타 취미·악기·미디·작곡·편곡 레슨

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S13 누르기 전](kmong-click-flow-20261214/S13-1before.jpg) | ![S13 누른 뒤](kmong-click-flow-20261214/S13-2after.jpg) |

<a id="s14"></a>
#### S14. 보컬·랩 레슨 선택

- 출발: `https://kmong.com/my-gigs/new`
- 누른 것: 2차 목록에서 '보컬·랩 레슨' 클릭 — 목록 항목 (텍스트: 보컬·랩 레슨)
- 도착: `https://kmong.com/my-gigs/new`
- 결과: 2차=보컬·랩 레슨 표시, 3차 카테고리 선택 상자가 새로 나타남(조건부 표시)

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S14 누르기 전](kmong-click-flow-20261214/S14-1before.jpg) | ![S14 누른 뒤](kmong-click-flow-20261214/S14-2after.jpg) |

<a id="s15"></a>
#### S15. 3차 카테고리 열기

- 출발: `https://kmong.com/my-gigs/new`
- 누른 것: '3차 카테고리' 선택 상자 클릭 — button (3차 카테고리*)
- 도착: `https://kmong.com/my-gigs/new`
- 결과: 3차 목록 2개: 보컬 레슨 · 랩 레슨

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S15 누르기 전](kmong-click-flow-20261214/S15-1before.jpg) | ![S15 누른 뒤](kmong-click-flow-20261214/S15-2after.jpg) |

<a id="s16"></a>
#### S16. 보컬 레슨 선택

- 출발: `https://kmong.com/my-gigs/new`
- 누른 것: 3차 목록에서 '보컬 레슨' 클릭 — 목록 항목 (텍스트: 보컬 레슨)
- 도착: `https://kmong.com/my-gigs/new`
- 결과: 카테고리 취미 레슨 > 보컬·랩 레슨 > 보컬 레슨 완성. 제목은 비워 둠. 다음 단계(제목 10자 이상 + '다음')는 새 서비스 초안이 생길 수 있어 누르지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S16 누르기 전](kmong-click-flow-20261214/S16-1before.jpg) | ![S16 누른 뒤](kmong-click-flow-20261214/S16-2after.jpg) |

### 3-3. 내 서비스 목록 → 임시 저장 서비스 편집 화면

<a id="s17"></a>
#### S17. ⋮ 더보기

- 출발: `https://kmong.com/my-gigs`
- 누른 것: 첫 번째 서비스(승인 전·임시 저장 12/10) 행의 더보기(⋮) 버튼 클릭 — button (⋮, '편집하기' 오른쪽)
- 도착: `https://kmong.com/my-gigs`
- 결과: 같은 화면에 작은 메뉴가 열림: '삭제' 1개뿐. '삭제'는 되돌릴 수 없어 누르지 않음(확인 창 여부·삭제 후 결과 미확인)
- 참고: 이 단계 시작 전 /my-gigs는 주소창에 직접 입력해 열었음(S16 신규 등록 화면을 저장 없이 닫기 위해 탭을 닫고 새 탭에서 시작)

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S17 누르기 전](kmong-click-flow-20261214/S17-1before.jpg) | ![S17 누른 뒤](kmong-click-flow-20261214/S17-2after.jpg) |

<a id="s18"></a>
#### S18. 최근 임시저장 배너

- 출발: `https://kmong.com/my-gigs`
- 누른 것: '최근 임시저장 내역을 불러와 이어서 작성해 보세요' 배너(오른쪽 날짜 2026.12.10 10:41 →) 클릭 — 배너 전체가 링크(빨간 테두리)
- 도착: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 결과: 가장 최근 임시 저장 서비스의 편집 화면으로 이동. 제목·카테고리(취미 레슨>보컬·랩 레슨>보컬 레슨)·왼쪽 목차(상세 정보/가격 정보/판매 핵심 정보/추가 정보)·하단 고정 버튼(임시 저장하기/제출하기) 표시. 쿼리값 15/1507/150701은 카테고리 번호

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S18 누르기 전](kmong-click-flow-20261214/S18-1before.jpg) | ![S18 누른 뒤](kmong-click-flow-20261214/S18-2after.jpg) |

<a id="s19"></a>
#### S19. 목차 가격 정보

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: 왼쪽 목차 '가격 정보' 클릭 — button (가격 정보)
- 도착: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 결과: 주소 변화 없음. 화면이 '가격 정보' 영역으로 스크롤됨: 기본 가격 STANDARD/DELUXE/PREMIUM 3단(제목 0/20, 설명 0/60), '패키지로 설정' 스위치(켜짐)

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S19 누르기 전](kmong-click-flow-20261214/S19-1before.jpg) | ![S19 누른 뒤](kmong-click-flow-20261214/S19-2after.jpg) |

<a id="s20"></a>
#### S20. 목차 판매 핵심 정보

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: 왼쪽 목차 '판매 핵심 정보' 클릭 — button (판매 핵심 정보)
- 도착: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 결과: 주소 변화 없음. 가격 정보 끝(레슨 시간·레슨 횟수·준비물 제공 비용·강의실 제공·맞춤 옵션 '+ 추가')과 접힌 '판매 핵심 정보'·'추가 정보' 카드가 보이는 위치로 스크롤. 카드는 접힌 상태 그대로

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S20 누르기 전](kmong-click-flow-20261214/S20-1before.jpg) | ![S20 누른 뒤](kmong-click-flow-20261214/S20-2after.jpg) |

<a id="s21"></a>
#### S21. 판매 핵심 정보 펼침

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: 접힌 '판매 핵심 정보' 카드의 펼침(∨) 클릭 — 카드 머리글 (판매 핵심 정보 · 작성하면 수익을 높일 수 있어요)
- 도착: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 결과: 주소 변화 없음. 카드가 펼쳐짐: 검색 키워드(0/5, 키워드 0/20, 엔터로 등록, 특수문자 < ` 불가) · 자주 묻는 질문(0/50, '+ 추가') · 작업 전 요청사항('+ 추가')

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S21 누르기 전](kmong-click-flow-20261214/S21-1before.jpg) | ![S21 누른 뒤](kmong-click-flow-20261214/S21-2after.jpg) |

<a id="s22"></a>
#### S22. 모집 형태 열기

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: 상세 정보 > 주요 특징의 '모집 형태' 선택 상자 클릭(열어 보기만 함) — 선택 상자 (모집 형태*)
- 도착: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 결과: 검색창이 있는 목록 3개: 개인레슨 · 그룹교육 · 기업강의. 아무것도 고르지 않고 Esc로 닫음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S22 누르기 전](kmong-click-flow-20261214/S22-1before.jpg) | ![S22 누른 뒤](kmong-click-flow-20261214/S22-2after.jpg) |

<a id="s23"></a>
#### S23. 취소 및 환불 규정

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: 서비스 설명 오른쪽 '취소 및 환불 규정 >' 클릭 — button (취소 및 환불 규정)
- 도착: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 결과: 주소 변화 없음. 오른쪽에 작은 안내 창이 열림: '서비스 등록 시 취소 및 환불 규정이 자동으로 적용돼요' + 기본 규정/참고 사항. X로 닫음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S23 누르기 전](kmong-click-flow-20261214/S23-1before.jpg) | ![S23 누른 뒤](kmong-click-flow-20261214/S23-2after.jpg) |

<a id="s24"></a>
#### S24. 카테고리 변경하기

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: 카테고리 옆 '변경하기' 클릭 — button (변경하기)
- 도착: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 결과: 주소 변화 없음. 확인 창: '다른 카테고리로 변경하시겠어요? 지금까지 작성한 내용은 임시저장돼요. 하지만 일부 항목은 다시 입력해야 해요.' 버튼 [아니요] [저장 후 변경하기]. '저장 후 변경하기'는 실제 임시 저장이 일어나므로 누르지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S24 누르기 전](kmong-click-flow-20261214/S24-1before.jpg) | ![S24 누른 뒤](kmong-click-flow-20261214/S24-2after.jpg) |

<a id="s25"></a>
#### S25. 아니요

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: 카테고리 변경 확인 창에서 '아니요' 클릭 — button (아니요)
- 도착: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 결과: 창이 닫히고 편집 화면 그대로. 저장 없음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S25 누르기 전](kmong-click-flow-20261214/S25-1before.jpg) | ![S25 누른 뒤](kmong-click-flow-20261214/S25-2after.jpg) |

<a id="s26"></a>
#### S26. 제목 편집

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: 서비스 제목 옆 '✎ 편집' 클릭 — button (편집)
- 도착: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 결과: 주소 변화 없음. '제목' 창: 현재 제목 입력칸(22/30), 최소 10자·허용 특수문자 안내, 버튼 [취소] [변경하기]. '취소'로 닫음(S27)

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S26 누르기 전](kmong-click-flow-20261214/S26-1before.jpg) | ![S26 누른 뒤](kmong-click-flow-20261214/S26-2after.jpg) |

<a id="s27"></a>
#### S27. 제목 창 취소

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: '제목' 창에서 '취소' 클릭 — button (취소)
- 도착: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 결과: 창이 닫히고 제목 그대로. 저장 없음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S27 누르기 전](kmong-click-flow-20261214/S27-1before.jpg) | ![S27 누른 뒤](kmong-click-flow-20261214/S27-2after.jpg) |

<a id="s28"></a>
#### S28. 가이드 보기

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: 오른쪽 위 '빠른 등록을 위한 가이드 보기 ↗' 클릭 — a (target=_blank)
- 도착: `https://kmong.com/support/expert-center/posts/754 (새 탭)`
- 결과: 새 탭에 전문가센터 글 '용역 서비스 등록 가이드'가 열림. 원래 편집 탭은 그대로 남음. 새 탭은 확인 후 닫음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S28 누르기 전](kmong-click-flow-20261214/S28-1before.jpg) | ![S28 누른 뒤](kmong-click-flow-20261214/S28-2after.jpg) |

<a id="s29"></a>
#### S29. kmong 로고

- 출발: `https://kmong.com/my-gigs/edit/{id}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701`
- 누른 것: 왼쪽 위 'kmong' 로고 클릭 — a (href=/)
- 도착: `https://kmong.com/`
- 결과: 크몽 첫 화면으로 이동. 편집 화면에서 아무것도 바꾸지 않아 '나가시겠어요?' 류 확인 창은 뜨지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S29 누르기 전](kmong-click-flow-20261214/S29-1before.jpg) | ![S29 누른 뒤](kmong-click-flow-20261214/S29-2after.jpg) |

### 3-4. 첫 화면 오른쪽 아래 '전문가로 시작하기' 안내 창

<a id="s30"></a>
#### S30. 전문가로 시작하기

- 출발: `https://kmong.com/`
- 누른 것: 오른쪽 아래 떠 있는 '전문가로 시작하기 ∨' 버튼 클릭 — button (전문가로 시작하기)
- 도착: `https://kmong.com/`
- 결과: 주소 변화 없음. 안내 창이 열림: '●●●님! 지금 첫 판매를 시작해 보세요' · 전문가 이용가이드 보기 · 진행률 40% · 전문가 프로필 등록하기(완료) · 전문가 인증하기(완료) · 내 서비스 등록하기 > · 자동응답 메시지 설정하기 > · 빠르게 첫 판매 만들기 >(지원금 최대 2만 5천원 지급) · 나중에 할게요

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S30 누르기 전](kmong-click-flow-20261214/S30-1before.jpg) | ![S30 누른 뒤](kmong-click-flow-20261214/S30-2after.jpg) |

<a id="s31"></a>
#### S31. 내 서비스 등록하기

- 출발: `https://kmong.com/ (안내 창)`
- 누른 것: 안내 창의 '내 서비스 등록하기 >' 클릭 — a (안내 창 항목)
- 도착: `https://kmong.com/my-gigs (새 탭)`
- 결과: 새 탭에 '내 서비스' 목록 화면이 열림(신규 등록 화면이 아니라 목록). 원래 탭은 첫 화면·안내 창 그대로

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S31 누르기 전](kmong-click-flow-20261214/S31-1before.jpg) | ![S31 누른 뒤](kmong-click-flow-20261214/S31-2after.jpg) |

<a id="s32"></a>
#### S32. 자동응답 메시지 설정하기

- 출발: `https://kmong.com/ (안내 창)`
- 누른 것: 안내 창의 '자동응답 메시지 설정하기 >' 클릭 — a (안내 창 항목)
- 도착: `https://kmong.com/seller/message-reaction-settings/auto-messages (새 탭)`
- 결과: 새 탭에 '자동 응답 관리' 화면: '반복되는 문의는 자동응답으로 관리해보세요' + [자동응답 등록하기]

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S32 누르기 전](kmong-click-flow-20261214/S32-1before.jpg) | ![S32 누른 뒤](kmong-click-flow-20261214/S32-2after.jpg) |

<a id="s33"></a>
#### S33. 자동응답 등록하기

- 출발: `https://kmong.com/seller/message-reaction-settings/auto-messages`
- 누른 것: '자동응답 등록하기' 클릭 — button (자동응답 등록하기)
- 도착: `https://kmong.com/seller/message-reaction-settings/auto-messages`
- 결과: 주소 변화 없음. 같은 화면에 입력 칸이 펼쳐짐: 노출 스위치(OFF), 부적절 내용 경고, 질문(이모지 선택+0/25), 답변(0/600), [등록하기]. 입력·등록하지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S33 누르기 전](kmong-click-flow-20261214/S33-1before.jpg) | ![S33 누른 뒤](kmong-click-flow-20261214/S33-2after.jpg) |

<a id="s34"></a>
#### S34. 빠르게 첫 판매 만들기

- 출발: `https://kmong.com/ (안내 창)`
- 누른 것: 안내 창의 '빠르게 첫 판매 만들기 >' 클릭 — 안내 창 항목 (div)
- 도착: `https://kmong.com/`
- 결과: 주소 변화 없음, 새 탭 없음. 안내 창 내용이 광고 선택으로 바뀜: '< 뒤로' · 하루 평균 노출 54배·클릭율 59배 · 비즈머니 1만원 무료 지급 · 루키 광고(49,000원/2주, 1만 5천원 할인) > · 클릭업 광고(100원~/1회 클릭) >

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S34 누르기 전](kmong-click-flow-20261214/S34-1before.jpg) | ![S34 누른 뒤](kmong-click-flow-20261214/S34-2after.jpg) |

<a id="s35"></a>
#### S35. 루키 광고

- 출발: `https://kmong.com/ (안내 창-광고 선택)`
- 누른 것: '루키 광고 >' 카드 클릭 — a (루키 광고 카드)
- 도착: `https://kmong.com/seller/kmong-ads/ROOKIE (새 탭)`
- 결과: 새 탭에 '광고 신청 > 루키' 화면: 단계 표시(광고 선택→결제→완료), 2주일 광고 비용 49,000원, 사용 가능한 비즈머니 0원, 신청 조건(최초 승인 후 60일 이내 서비스). '루키 광고 신청하기'는 결제 단계라 누르지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S35 누르기 전](kmong-click-flow-20261214/S35-1before.jpg) | ![S35 누른 뒤](kmong-click-flow-20261214/S35-2after.jpg) |

<a id="s36"></a>
#### S36. 클릭업 광고

- 출발: `https://kmong.com/ (안내 창-광고 선택)`
- 누른 것: '클릭업 광고 >' 카드 클릭 — a (클릭업 광고 카드)
- 도착: `https://kmong.com/seller/click-up (새 탭)`
- 결과: 새 탭에 '클릭업' 화면: CPC 광고 설명, 내 비즈머니 0원 [충전하기], 광고 소개·자주 묻는 질문 >, 광고 신청하기, 상품·결제 안내. 충전·신청은 누르지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S36 누르기 전](kmong-click-flow-20261214/S36-1before.jpg) | ![S36 누른 뒤](kmong-click-flow-20261214/S36-2after.jpg) |

<a id="s37"></a>
#### S37. 뒤로

- 출발: `https://kmong.com/ (안내 창-광고 선택)`
- 누른 것: '< 뒤로' 클릭 — button (뒤로)
- 도착: `https://kmong.com/`
- 결과: 안내 창이 처음 목록(진행률 40%, 할 일 5개)으로 돌아감

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S37 누르기 전](kmong-click-flow-20261214/S37-1before.jpg) | ![S37 누른 뒤](kmong-click-flow-20261214/S37-2after.jpg) |

<a id="s38"></a>
#### S38. 전문가 이용가이드 보기

- 출발: `https://kmong.com/ (안내 창)`
- 누른 것: 안내 창의 '전문가 이용가이드 보기' 밑줄 링크 클릭 — a (전문가 이용가이드 보기)
- 도착: `https://kmong.com/support/expert-center/posts/583 (새 탭)`
- 결과: 새 탭에 전문가센터 공지 '[서비스 소개] 크몽 이용가이드: 전문가 편'

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S38 누르기 전](kmong-click-flow-20261214/S38-1before.jpg) | ![S38 누른 뒤](kmong-click-flow-20261214/S38-2after.jpg) |

### 3-5. 계정 메뉴 → 내 프로필

<a id="s39"></a>
#### S39. 프로필 사진 hover

- 출발: `https://kmong.com/`
- 누른 것: 오른쪽 위 프로필 사진에 마우스 올림 → 계정 메뉴 — 프로필 사진(●) + ∨
- 도착: `https://kmong.com/`
- 결과: 계정 메뉴 7개: 마이크몽(/seller/dashboard) · 프로필 관리(/@{닉네임}) · 내 정보 관리 > · 고객센터(/support/customer-center) · 전문가센터 · 비즈계정 신청(/kmongbiz/create) · 로그아웃

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S39 누르기 전](kmong-click-flow-20261214/S39-1before.jpg) | ![S39 누른 뒤](kmong-click-flow-20261214/S39-2after.jpg) |

<a id="s40"></a>
#### S40. 내 정보 관리

- 출발: `https://kmong.com/ (계정 메뉴)`
- 누른 것: '내 정보 관리 >' 클릭·마우스 올림 — button (내 정보 관리)
- 도착: `https://kmong.com/`
- 결과: **[미확인]** 하위 메뉴가 화면에 나타나지 않음(자동 조작으로 3회 시도). 하위 항목과 도착 주소는 미확인

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S40 누르기 전](kmong-click-flow-20261214/S40-1before.jpg) | ![S40 누른 뒤](kmong-click-flow-20261214/S40-2after.jpg) |

<a id="s41"></a>
#### S41. 프로필 관리

- 출발: `https://kmong.com/ (계정 메뉴)`
- 누른 것: '프로필 관리' 클릭 — a (href=/@{닉네임})
- 도착: `https://kmong.com/@{닉네임}`
- 결과: 내 공개 프로필 화면: 닉네임 옆 [편집], 사진 연필, 활동 정보(+ 활동 정보 편집, 총 작업 수·만족도·지역·연락 가능 시간·평균 응답 시간), 소개(필수, + 편집), 포트폴리오, 개인 이력/회사 정보 탭

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S41 누르기 전](kmong-click-flow-20261214/S41-1before.jpg) | ![S41 누른 뒤](kmong-click-flow-20261214/S41-2after.jpg) |

<a id="s42"></a>
#### S42. + 활동 정보 편집

- 출발: `https://kmong.com/@{닉네임}`
- 누른 것: 활동 정보의 '+ 활동 정보 편집' 클릭 — button (+ 활동 정보 편집)
- 도착: `https://kmong.com/@{닉네임}`
- 결과: 주소 변화 없음. '활동 지역' 창: 지역 선택 상자(현재값 표시), [취소] [저장(바꾸기 전엔 비활성)]. '취소'로 닫음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S42 누르기 전](kmong-click-flow-20261214/S42-1before.jpg) | ![S42 누른 뒤](kmong-click-flow-20261214/S42-2after.jpg) |

<a id="s43"></a>
#### S43. 소개 + 편집

- 출발: `https://kmong.com/@{닉네임}`
- 누른 것: 소개의 '+ 편집' 클릭 — button (+ 편집)
- 도착: `https://kmong.com/@{닉네임}`
- 결과: 주소 변화 없음. '소개' 창: 자기 소개 입력칸(0/255 기준, 현재 글자 수 표시), [취소] [저장]. 입력값은 흐림 처리. '취소'로 닫음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S43 누르기 전](kmong-click-flow-20261214/S43-1before.jpg) | ![S43 누른 뒤](kmong-click-flow-20261214/S43-2after.jpg) |

<a id="s44"></a>
#### S44. 닉네임 편집

- 출발: `https://kmong.com/@{닉네임}`
- 누른 것: 닉네임 옆 '편집' 클릭 — button (편집)
- 도착: `https://kmong.com/@{닉네임}`
- 결과: 주소 변화 없음. '닉네임' 창: 입력칸(최대 17자), 규칙 3개(변경 후 30일 제한·진행 중 거래 있으면 불가·한글/영문/숫자만, 이메일 아이디와 같은 문자열 불가), [취소] [저장(비활성)]. 입력값은 흐림 처리. '취소'로 닫음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S44 누르기 전](kmong-click-flow-20261214/S44-1before.jpg) | ![S44 누른 뒤](kmong-click-flow-20261214/S44-2after.jpg) |

<a id="s45"></a>
#### S45. 회사 정보 탭

- 출발: `https://kmong.com/@{닉네임}`
- 누른 것: 이력 카드의 '회사 정보' 탭 클릭 — 탭 버튼 (회사 정보)
- 도착: `https://kmong.com/@{닉네임}`
- 결과: 주소 변화 없음. 카드가 '회사 정보'(회사명·설립연도·인원 수 예시, + 회사 정보로 전문성을 명확히 보여줄 수 있어요)로 바뀜. 안내문 '활동 형태에 맞는 유형을 선택해 주세요. 선택한 유형에 따라 표시되는 정보가 달라져요' → 프로필 유형 설정일 수 있어 바로 '개인 이력'으로 되돌림

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S45 누르기 전](kmong-click-flow-20261214/S45-1before.jpg) | ![S45 누른 뒤](kmong-click-flow-20261214/S45-2after.jpg) |

<a id="s46"></a>
#### S46. 개인 이력 탭 + 새로고침

- 출발: `https://kmong.com/@{닉네임}`
- 누른 것: '개인 이력' 탭 다시 클릭 후 새로고침해 원래 상태 확인 — 탭 버튼 (개인 이력) + 새로고침
- 도착: `https://kmong.com/@{닉네임}`
- 결과: 새로고침 후에도 '개인 이력'이 선택된 상태(경력 사항 '+ 총 경력 입력', 상세 경력 예시). 원래 상태로 돌아온 것 확인. 탭 클릭 자체가 서버에 저장되는지는 미확인

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S46 누르기 전](kmong-click-flow-20261214/S46-1before.jpg) | ![S46 누른 뒤](kmong-click-flow-20261214/S46-2after.jpg) |

### 3-6. 마이크몽 왼쪽 메뉴 전체

<a id="s47"></a>
#### S47. 판매 관리

- 출발: `https://kmong.com/seller/dashboard`
- 누른 것: 왼쪽 메뉴 '판매 관리' 클릭 — a (판매 관리)
- 도착: `https://kmong.com/seller/order-list`
- 결과: '판매 관리' 화면: 진행중/작업물 발송/취소·문제 해결 0건, 수정 요청·발송 지연·거래 완료·주문 취소, 상태·기간·닉네임 검색, 정렬 4종, 세금계산서 신청, 엑셀 다운로드. 왼쪽 아래 '엔터프라이즈 전문가 등록하기' 배너

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S47 누르기 전](kmong-click-flow-20261214/S47-1before.jpg) | ![S47 누른 뒤](kmong-click-flow-20261214/S47-2after.jpg) |

<a id="s48"></a>
#### S48. 보낸 제안

- 출발: `https://kmong.com/seller/order-list`
- 누른 것: 왼쪽 메뉴 '보낸 제안' 클릭 — a (보낸 제안)
- 도착: `https://kmong.com/seller/proposals?filter=ALL&meetingStatus=ALL`
- 결과: '보낸 제안' 화면: 오늘 보낼 수 있는 제안 5개, 제안 전체/미팅 전체 필터, 응답 대기중 체크, '프로젝트에 제안한 내역이 없습니다'

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S48 누르기 전](kmong-click-flow-20261214/S48-1before.jpg) | ![S48 누른 뒤](kmong-click-flow-20261214/S48-2after.jpg) |

<a id="s49"></a>
#### S49. 일정 관리

- 출발: `https://kmong.com/seller/proposals?filter=ALL&meetingStatus=ALL`
- 누른 것: 왼쪽 메뉴 '일정 관리' 클릭 — a (일정 관리)
- 도착: `https://kmong.com/seller/schedule`
- 결과: '일정 관리' 화면 + 첫 방문 안내 창('거래와 개인 일정 모두 크몽에서 쉽게 관리해 보세요!', 크몽 일정/개인 일정 카드, 넘김 4장). 뒤 화면: 일정 등록하기, 목록/주간/월간 보기, 크몽 일정·개인 일정 등록하기

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S49 누르기 전](kmong-click-flow-20261214/S49-1before.jpg) | ![S49 누른 뒤](kmong-click-flow-20261214/S49-2after.jpg) |

<a id="s50"></a>
#### S50. 안내 창 X

- 출발: `https://kmong.com/seller/schedule`
- 누른 것: 안내 창 오른쪽 위 X 클릭 → 왼쪽 메뉴 '포트폴리오'에 표시 — button (X)
- 도착: `https://kmong.com/seller/schedule`
- 결과: 안내 창이 닫히고 일정 관리 본 화면이 보임. 왼쪽 메뉴 아래쪽(광고 신청·관리 >, 비즈머니, 구독 관리, 전문가 등급, 전문가 응답 관리 >)이 보이는 위치

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S50 누르기 전](kmong-click-flow-20261214/S50-1before.jpg) | ![S50 누른 뒤](kmong-click-flow-20261214/S50-2after.jpg) |

<a id="s51"></a>
#### S51. 포트폴리오

- 출발: `https://kmong.com/seller/schedule`
- 누른 것: 왼쪽 메뉴 '포트폴리오' 클릭 — a (포트폴리오)
- 도착: `https://kmong.com/seller/portfolios`
- 결과: '포트폴리오' 화면: 빈 상태 + [포트폴리오 등록하기]

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S51 누르기 전](kmong-click-flow-20261214/S51-1before.jpg) | ![S51 누른 뒤](kmong-click-flow-20261214/S51-2after.jpg) |

<a id="s52"></a>
#### S52. 수익금·정산

- 출발: `https://kmong.com/seller/portfolios`
- 누른 것: 왼쪽 메뉴 '수익금 · 정산' 클릭 — a (수익금 · 정산)
- 도착: `https://kmong.com/seller/profits_history`
- 결과: '수익관리' 화면(다른 디자인의 예전 화면, 왼쪽 메뉴가 안에서 스크롤됨): 출금 가능/예정/출금 완료 수익금 0원, 수익금 기준/판매금액 기준, 일별/월별 그래프, 수익금 내역·출금 내역·월별 수수료·세금계산서 탭

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S52 누르기 전](kmong-click-flow-20261214/S52-1before.jpg) | ![S52 누른 뒤](kmong-click-flow-20261214/S52-2after.jpg) |

<a id="s53"></a>
#### S53. 광고 신청·관리

- 출발: `https://kmong.com/seller/profits_history`
- 누른 것: 왼쪽 메뉴 '광고 신청 · 관리' 클릭 — a (광고 신청 · 관리)
- 도착: `https://kmong.com/seller/click-up`
- 결과: '클릭업' 광고 화면(S36과 같은 화면): 내 비즈머니 0원 [충전하기], 광고 소개·자주 묻는 질문 >, 예시 지표(노출 수·클릭 수·평균 클릭 비용·총 비용), [광고 신청하기]

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S53 누르기 전](kmong-click-flow-20261214/S53-1before.jpg) | ![S53 누른 뒤](kmong-click-flow-20261214/S53-2after.jpg) |

<a id="s54"></a>
#### S54. 비즈머니

- 출발: `https://kmong.com/seller/click-up`
- 누른 것: 왼쪽 메뉴 '비즈머니' 클릭 — a (비즈머니)
- 도착: `https://kmong.com/seller/bizmoney`
- 결과: '비즈머니' 화면: 총/적립/충전 비즈머니 0원, [환불(비활성)] [충전], 비즈머니 일별 내역 / 충전·취소 환불 내역 탭, 월 선택, 비즈머니 안내

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S54 누르기 전](kmong-click-flow-20261214/S54-1before.jpg) | ![S54 누른 뒤](kmong-click-flow-20261214/S54-2after.jpg) |

<a id="s55"></a>
#### S55. 구독 관리

- 출발: `https://kmong.com/seller/bizmoney`
- 누른 것: 왼쪽 메뉴 '구독 관리' 클릭 — a (href=/seller/membership)
- 도착: `https://kmong.com/seller/membership/products`
- 결과: /seller/membership 이 /seller/membership/products 로 바뀌어 열림. '전문가 부스트' 소개 화면(왼쪽 메뉴 없음): 매출 성장을 위한 데이터 분석 솔루션, [상품 구성 보기], 상위 그룹과 비교 예시

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S55 누르기 전](kmong-click-flow-20261214/S55-1before.jpg) | ![S55 누른 뒤](kmong-click-flow-20261214/S55-2after.jpg) |

<a id="s56"></a>
#### S56. 전문가 등급

- 출발: `https://kmong.com/seller/dashboard`
- 누른 것: 왼쪽 메뉴 '전문가 등급' 클릭 (구독 관리 화면엔 왼쪽 메뉴가 없어 마이크몽으로 돌아와서 진행) — a (전문가 등급)
- 도착: `https://kmong.com/seller/my-grade`
- 결과: '전문가 등급' 화면: 12월 등급 NEW, 내 현황(누적 판매·금액·활성화·만족도·메시지 응답률·작업일 준수율·거래 성공률), 승급 조건 >, 전문가 등급 소개 >, 자주 묻는 질문

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S56 누르기 전](kmong-click-flow-20261214/S56-1before.jpg) | ![S56 누른 뒤](kmong-click-flow-20261214/S56-2after.jpg) |

<a id="s57"></a>
#### S57. 전문가 응답 관리

- 출발: `https://kmong.com/seller/my-grade`
- 누른 것: 왼쪽 메뉴 '전문가 응답 관리 >' 클릭 — a (전문가 응답 관리)
- 도착: `https://kmong.com/seller/message-reaction-settings`
- 결과: '활동 상태 설정' 화면: 휴가 모드 스위치, 지금 상담 가능 스위치, 자동응답(설정 바로가기 > + 스위치), 야간 방해 금지 설정(설정 바로가기 >). 스위치는 건드리지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S57 누르기 전](kmong-click-flow-20261214/S57-1before.jpg) | ![S57 누른 뒤](kmong-click-flow-20261214/S57-2after.jpg) |

<a id="s58"></a>
#### S58. 계정 설정

- 출발: `https://kmong.com/seller/message-reaction-settings`
- 누른 것: 왼쪽 메뉴 '계정 설정' 클릭 — a (href=/my_profile)
- 도착: `https://kmong.com/my_profile (새 탭)`
- 결과: 새 탭에 '계정 설정 > 내 정보': 닉네임(수정), 이메일(감춰진 정보 보기), 연동된 계정, 휴대폰 본인인증(감춰진 정보 보기·재인증), 환불 계좌 정보. 입력값은 모두 흐림 처리, '감춰진 정보 보기'는 누르지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S58 누르기 전](kmong-click-flow-20261214/S58-1before.jpg) | ![S58 누른 뒤](kmong-click-flow-20261214/S58-2after.jpg) |

<a id="s59"></a>
#### S59. 알림 설정

- 출발: `https://kmong.com/my_profile`
- 누른 것: 계정 설정 왼쪽 목록 '알림 설정' 클릭 — a (알림 설정)
- 도착: `https://kmong.com/my_profile/mail_settings`
- 결과: '알림 설정': 마케팅 혜택 알림(앱/SMS/이메일), 엔터프라이즈 알림 2종, 야간 방해 금지 설정. 스위치는 건드리지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S59 누르기 전](kmong-click-flow-20261214/S59-1before.jpg) | ![S59 누른 뒤](kmong-click-flow-20261214/S59-2after.jpg) |

<a id="s60"></a>
#### S60. 보안 설정

- 출발: `https://kmong.com/my_profile/mail_settings`
- 누른 것: '보안 설정' 클릭 — a (보안 설정)
- 도착: `https://kmong.com/my_profile/security`
- 결과: '보안 설정': 2단계 인증 설정 스위치, 새로운 기기 인증 알림 발송 스위치, 인증 기기 목록 [기기 목록 보기]

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S60 누르기 전](kmong-click-flow-20261214/S60-1before.jpg) | ![S60 누른 뒤](kmong-click-flow-20261214/S60-2after.jpg) |

<a id="s61"></a>
#### S61. 비밀번호 변경

- 출발: `https://kmong.com/my_profile/security`
- 누른 것: '비밀번호 변경' 클릭 — a (비밀번호 변경)
- 도착: `https://kmong.com/my_profile/change_password`
- 결과: '비밀번호 변경': 현재 비밀번호, 변경할 비밀번호, 한번 더 입력, [변경하기]. 입력하지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S61 누르기 전](kmong-click-flow-20261214/S61-1before.jpg) | ![S61 누른 뒤](kmong-click-flow-20261214/S61-2after.jpg) |

<a id="s62"></a>
#### S62. 회원 탈퇴

- 출발: `https://kmong.com/my_profile/change_password`
- 누른 것: '회원 탈퇴' 클릭(화면 보기만) — a (회원 탈퇴)
- 도착: `https://kmong.com/my_profile/leave`
- 결과: '회원 탈퇴': 떠나는 이유 7개(선택), 이메일 확인 입력, 주의 사항. 아무것도 고르거나 입력하지 않음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S62 누르기 전](kmong-click-flow-20261214/S62-1before.jpg) | ![S62 누른 뒤](kmong-click-flow-20261214/S62-2after.jpg) |

<a id="s63"></a>
#### S63. 전문가 정보

- 출발: `https://kmong.com/my_profile/leave`
- 누른 것: '전문가 정보 ∨' 클릭 — a (href=/my_profile/seller)
- 도착: `https://kmong.com/my_profile/seller/settings`
- 결과: 하위 메뉴(기본 정보 /my_profile/seller/settings, 인증 정보 /my_profile/seller/certifications)가 펼쳐지고 '기본 정보'가 열림: 전문가 등급(내 전문가 등급 확인 >), 프로필 완성도 50%(프로필 편집 >), 연락 가능한 번호·시간, 안심번호·공개 여부(각 수정). 번호는 흐림 처리

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S63 누르기 전](kmong-click-flow-20261214/S63-1before.jpg) | ![S63 누른 뒤](kmong-click-flow-20261214/S63-2after.jpg) |

<a id="s64"></a>
#### S64. 인증 정보

- 출발: `https://kmong.com/my_profile/seller/settings`
- 누른 것: '인증 정보' 클릭 — a (인증 정보)
- 도착: `https://kmong.com/my_profile/seller/certifications`
- 결과: '전문가 정보(개인 전문가)': 실명·주민등록번호·수익금 출금 은행·출금 계좌 [확인], 사업자 인증하러 가기, 주의 사항. 값이 있는 칸은 흐림 + 이미지에서 검게 가림

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S64 누르기 전](kmong-click-flow-20261214/S64-1before.jpg) | ![S64 누른 뒤](kmong-click-flow-20261214/S64-2after.jpg) |

<a id="s65"></a>
#### S65. 전문가 센터

- 출발: `https://kmong.com/seller/message-reaction-settings`
- 누른 것: 왼쪽 메뉴 '전문가 센터' 클릭 — a (target=_blank)
- 도착: `https://kmong.com/support/expert-center (새 탭)`
- 결과: 새 탭에 '크몽 전문가센터' 첫 화면: 검색창, 추천 검색어(서비스 등록·정산·수수료·프로필·리뷰·광고), 전문가 필수 매뉴얼 STEP1~4

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S65 누르기 전](kmong-click-flow-20261214/S65-1before.jpg) | ![S65 누른 뒤](kmong-click-flow-20261214/S65-2after.jpg) |

### 3-7. 맨 위 머리글 아이콘 / 할 일 버튼

<a id="s66"></a>
#### S66. 주문 관리

- 출발: `https://kmong.com/seller/dashboard`
- 누른 것: 맨 위 '주문 관리' 클릭 — a (href=/buyer/order-list)
- 도착: `https://kmong.com/buyer/order-list`
- 결과: 구매자 쪽 '구매 관리' 화면으로 바뀜(왼쪽 메뉴: 내 프로젝트·구매 관리·크몽 캐시·충전 >·쿠폰·결제 내역·계정 설정, 전문가 모드 스위치는 꺼진 모양). 진행중/작업물 도착/취소·문제 해결 0건. 마이크몽으로 다시 가면 전문가 모드는 켜진 상태 그대로였음

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S66 누르기 전](kmong-click-flow-20261214/S66-1before.jpg) | ![S66 누른 뒤](kmong-click-flow-20261214/S66-2after.jpg) |

<a id="s67"></a>
#### S67. 알림(종)

- 출발: `https://kmong.com/buyer/order-list`
- 누른 것: 맨 위 종 모양(알림) 아이콘 클릭 — button (알림목록 열기)
- 도착: `https://kmong.com/buyer/order-list`
- 결과: 주소 변화 없음. 알림 창: 거래 알림 / 크몽 알림 탭, '놓친 알림 없이 모두 확인하셨어요!', 최근 30일 보관 안내 (전 단계 사진의 빨간 테두리는 오른쪽 아이콘 묶음 전체에 그려짐)

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S67 누르기 전](kmong-click-flow-20261214/S67-1before.jpg) | ![S67 누른 뒤](kmong-click-flow-20261214/S67-2after.jpg) |

<a id="s68"></a>
#### S68. 찜(하트)

- 출발: `https://kmong.com/buyer/order-list`
- 누른 것: 맨 위 하트(찜) 아이콘 클릭 — a (href=/my-bookmarks)
- 도착: `https://kmong.com/my-bookmarks`
- 결과: '나의 찜목록': 서비스 전체(0)·포트폴리오 전체(0), [찜하러 가기], 회원님 맞춤 추천 서비스(광고)

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S68 누르기 전](kmong-click-flow-20261214/S68-1before.jpg) | ![S68 누른 뒤](kmong-click-flow-20261214/S68-2after.jpg) |

<a id="s69"></a>
#### S69. 메시지(말풍선)

- 출발: `https://kmong.com/my-bookmarks`
- 누른 것: 맨 위 말풍선(메시지) 아이콘 클릭 — a (href=/inboxes)
- 도착: `https://kmong.com/inboxes?inbox_group_id=&partner_id=`
- 결과: '메시지' 화면(전체·안읽음·거래중·즐겨찾기 탭, '메시지가 없어요') + 첫 방문 안내 창 '메시지 리스트 탭을 사용해 빠르게 메시지를 확인해 보세요'(크몽이 만든 예시 화면), 오른쪽 아래 [메시지 설정 ∨]

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S69 누르기 전](kmong-click-flow-20261214/S69-1before.jpg) | ![S69 누른 뒤](kmong-click-flow-20261214/S69-2after.jpg) |

<a id="s70"></a>
#### S70. 지금 해야할 일 서비스 등록하기

- 출발: `https://kmong.com/seller/dashboard`
- 누른 것: '지금 해야할 일 > 내 서비스 등록하기'의 [서비스 등록하기] 클릭 — a (href=/my-gigs)
- 도착: `https://kmong.com/my-gigs (새 탭)`
- 결과: 새 탭에 '내 서비스' 목록. 이름은 '서비스 등록하기'지만 신규 등록 화면(/my-gigs/new)이 아니라 목록으로 감. 원래 탭은 마이크몽 그대로

| 누르기 전 (빨간 테두리 = 누를 곳) | 누른 뒤 |
|---|---|
| ![S70 누르기 전](kmong-click-flow-20261214/S70-1before.jpg) | ![S70 누른 뒤](kmong-click-flow-20261214/S70-2after.jpg) |

## 4. 누르지 않고 주소만 확인한 링크

| 위치 | 버튼 | 주소 | 비고 |
|---|---|---|---|
| 마이크몽 내 현황 오른쪽 위 | 전문가 Boost 알아보기 > | /seller/membership/products | S55 구독 관리와 같은 화면 |
| 마이크몽 카드 | 매뉴얼 보러가기 | /support/expert-center/categories/13 | 새 탭 |
| 마이크몽 카드 | 가이드 보러가기 | /support/expert-center/categories/66 | 새 탭 |
| 마이크몽 카드 | 광고 상품 보러가기 | /seller/kmong-ads | 새 탭 |
| 계정 메뉴 | 고객센터 | /support/customer-center |  |
| 계정 메뉴 | 비즈계정 신청 | /kmongbiz/create |  |
| 맨 위 | 엔터프라이즈 기업용 | /enterprise |  |
| 맨 위 | 크몽 Biz | /biz/about |  |
| 맨 위 프로필 사진 | (사진 자체 클릭) | /buyer/order-list | 주문 관리와 같은 주소 |
| 계정 설정 > 전문가 정보 | 기본 정보 / 인증 정보 | /my_profile/seller/settings · /my_profile/seller/certifications | S63·S64에서 직접 확인 |

## 5. 실측하면서 알게 된 점

- `서비스 등록하기`라는 이름의 버튼이 두 군데 있는데 가는 곳이 다름: 내 서비스 목록 위 버튼은 `/my-gigs/new`(새 등록, S09), 마이크몽 할 일·전문가로 시작하기 안내 창의 버튼은 `/my-gigs`(목록, S31·S70, 새 탭).
- 새 등록 화면(`/my-gigs/new`)의 첫 단계는 제목 + 카테고리 1·2·3차만 받음. 3차 카테고리 칸은 2차를 고른 뒤에야 나타남(S14). 빈칸으로 `다음`을 누르면 주소는 그대로이고 오류 문구만 나옴(S10).
- 편집 화면 주소에는 카테고리 번호가 쿼리로 붙음: `rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701` (취미 레슨 > 보컬·랩 레슨 > 보컬 레슨).
- 편집 화면의 카테고리 `변경하기`는 바로 바뀌지 않고 확인 창이 뜸: "지금까지 작성한 내용은 임시저장돼요" + [아니요] [저장 후 변경하기] (S24). 즉 카테고리 변경 = 임시 저장 발생.
- 편집 화면의 제목 `편집`·`취소 및 환불 규정`·왼쪽 목차·접힌 카드는 모두 주소가 바뀌지 않는 같은 화면 안 동작(S19~S27).
- 내 서비스 목록의 `⋮` 메뉴에는 `삭제` 하나만 있음(S17).
- `주문 관리`(맨 위)는 구매자 쪽 `/buyer/order-list`(구매 관리)로 감. 판매 쪽은 왼쪽 메뉴 `판매 관리` `/seller/order-list`(S47 vs S66).
- `구독 관리`(`/seller/membership`)는 `/seller/membership/products`(전문가 부스트 소개)로 바뀌어 열리고 왼쪽 메뉴가 없음(S55).
- `수익금 · 정산`(`/seller/profits_history`)만 화면 디자인이 다름(예전 화면 모양, S52).
- `계정 설정`·`전문가 센터`·안내 창 링크 대부분은 새 탭으로 열림(S28·S31·S32·S35·S36·S38·S58·S65·S70).
- `내 정보 관리 >` 하위 메뉴는 자동 조작으로 열리지 않아 미확인(S40). 사람이 마우스로 직접 확인 필요.

## 6. 한계

- 한 계정(승인 전 서비스 3개, 판매·주문·메시지 0건)으로 본 화면이라, 판매중/주문 있음 상태의 버튼은 이 문서에 없음.
- 저장·제출·삭제·결제 버튼 뒤의 화면은 들어가지 않았음(팀 규칙: 별도 승인 없는 외부 플랫폼 저장·게시·삭제 금지).
- 맨 위 카테고리 줄(디자인·마케팅 등)과 첫 화면 배너·카테고리 아이콘은 이번 범위(전문가가 레슨을 올리는 흐름)에서 제외.
