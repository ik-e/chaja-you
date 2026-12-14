# STEP 05 — R03 원본 교차검증 보고서 (2026-12-14)

## 범위 및 결론
R01 공식 지정본 a57b14c66e69e1a2b14b3f710325565f82da3a81의 134개 ID와 후보 2개 유지. STEP04 체크리스트 및 근거 색인 136개 행·8종 판정 대조. 기존 자료만 검증하고 신규 외부 플랫폼 조작·팀 통합·DB 검토 미실시.
기존 링크 368개(라인 앵커별 URL 포함), 5개 고정 커밋의 재귀 트리에서 커밋별 고유 경로 244개 확인, 누락 0. 링크 존재는 내용 적합성을 보장하지 않는다.
이번 직접 재열람 PNG 37장. 기존 STEP04 및 과거 직접 대조 결과와 보고/색인을 구별. 36개 스크린샷 셀 변경; STEP03 CRUD 전이 판정 유지. 모든 O는 한정 화면/상태의 증거 확보이며 업무 완료가 아니다.

| 자료 | O | △ | X | L | — | □ |
| --- | --- | --- | --- | --- | --- | --- |
| URL | 7 | 85 | 42 | 0 | 0 | 0 |
| 스크린샷 | 72 | 5 | 57 | 0 | 0 | 0 |
| 영상/행동 | 7 | 96 | 31 | 0 | 0 | 0 |
| HTML | 0 | 10 | 124 | 0 | 0 | 0 |
| DOM | 0 | 26 | 108 | 0 | 0 | 0 |
| JS | 0 | 6 | 127 | 1 | 0 | 0 |
| 요청 | 0 | 35 | 99 | 0 | 0 | 0 |
| 응답 | 0 | 34 | 100 | 0 | 0 | 0 |
| 전체 | 86 | 297 | 688 | 1 | 0 | 0 |

STEP04 전체 O53/△331/X687/L1 → STEP05 O86/△297/X688/L1. 합계 1072(추가 후보 16셀 제외). 스크린샷 O72/△5/X57. 기존 X에서 O로 바뀐 수 2, △→O 31, △→X 3.

## 판정 수정 내역
| ID | 이전 | 수정 | 근거 범위 |
| --- | --- | --- | --- |
| KMONG-P01 | X | O | K10 로그인 홈 및 전문가센터 메뉴 직접 확인. 첫 판매 준비 진행률 80%; 전문가 프로필 등록·전문가 인증 완료 표시. 프로필 자체 완성률 및 홈→관리 연속 전이는 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/04_login_account_menu.png) |
| KMONG-P01.1 | △ | O | K10 계정 메뉴 열림·전문가센터 메뉴 확인. 클릭 이후 경로는 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/04_login_account_menu.png) |
| KMONG-P08.2 | △ | O | K11 상세 정보의 이미지·동영상 영역 및 규격 UI 직접 확인. 전체 영역·서버 검증은 별도. K3/R05와 동일 실행 아님. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/03_detail_desc_meta_image.png) |
| KMONG-P08.2.1 | △ | O | K11 오프라인 지역·상세주소 필수 안내 및 빈 주소 오류 UI 직접 확인. 온라인 분기 전체 및 저장 결과 미확인; K5OLD 별도. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/04_detail_place.png) |
| KMONG-P08.3.1 | △ | O | K11 3종 가격 패키지와 추가 가격 버튼 직접 확인. 펼친 옵션·저장 결과 미확인; K5OLD 별도. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/05_price_text.png) |
| KMONG-P08.4 | △ | O | K11 키워드·FAQ·작업 전 요청사항 표시 확인. 저장 결과 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/07_core_keyword_faq.png) |
| TALING-P04.1 | △ | O | 이력 추가 팝업과 최대 10MB 안내 확인. 배경 이력(권장사항) 표시; 첨부의 서버 필수 제약 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/03_career_modal_file_required.png) |
| TALING-P05.1 | △ | X | 기존 연결 캡처는 오프라인 생성 팝업 P05.2이며 메뉴 화면 자체가 아님. T11AM 행동 JSON과 O 전이는 유지. |
| TALING-P06.2 | △ | O | 클래스 요약 및 상세 소개 화면 직접 확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/07_class_intro.png) |
| TALING-P06.3 | △ | O | T11 회차·커리큘럼 및 첨부 UI 확인. T5OLD 관측과 별개; 회차 저장 전후 인과 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/08_rounds_curriculum.png) |
| TALING-P06.5 | △ | O | 승인 메시지·태그·영상 영역 확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/10_etc_approval_tags.png) |
| TALING-P06.6 | △ | O | 공지사항 입력 영역 직접 확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/11_notice.png) |
| TALING-P06.8 | △ | O | 변경사항 저장 완료 안내·심사 제출 버튼 활성·임시 저장 상태 확인. 심사 제출 성공과 다름. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/13_saved.png) |
| TALING-P07 | △ | O | 클래스 미리보기 라벨·총 4회 180,000원·열린 일정 없음 확인. 실제 공개 클래스 아님. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/15_preview_top.png) |
| SOOMGO-P01 | △ | O | 11/24 고수 모드 대표 홈 확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/01_home.png) |
| SOOMGO-P01.1 | △ | O | 11/24 고수 계정 메뉴·고객전환 버튼 확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/02_user_menu.png) |
| SOOMGO-P03 | △ | O | 실제 고객 모드 받은 견적 화면. 기존 03_customer_home.png는 고수 GNB가 남은 홈이므로 고객 화면 근거에서 제외. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/03_customer_mode_home.png) / 반증: 고객 홈 파일명과 달리 고수 GNB가 남은 화면. 고객 모드 확정 근거로 사용하지 않음. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/03_customer_home.png) |
| SOOMGO-P06.1 | △ | O | S10 별도 사례의 내 소개 편집 팝업 확인. S11과 같은 실행으로 합치지 않음. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/soomgo-mvp-20261210/02_intro_modal_open.png) |
| SOOMGO-P07 | △ | O | S24 제공 서비스 1개 및 연필·휴지통 아이콘 확인. 서비스 연결 해제의 실행·성공은 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/08_profile_services_page.png) |
| SOOMGO-P08 | △ | O | S24 미디 레슨 프로그램·목적 질문 및 저장 비활성 확인. 다른 레슨 질문·저장 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/11_service_detail_configuration_full.png) |
| SOOMGO-P10 | △ | O | 마켓 상품 가격·관리 목록 화면 확인. 레슨 제공 서비스 CRUD 포함 여부 보류. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/soomgo-reentry-20261211/09_market_product_price.png) |
| SOOMGO-P11 | △ | O | 스마트견적 진입 화면 확인. 레슨 등록 CRUD 포함 여부 보류. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/soomgo-reentry-20261211/10_smart_quote_entry.png) |
| PROMPIE-P01.1 | △ | O | P10 별도 사례 내 프로필 수정 메뉴 및 의뢰인 전환 표시 확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/04_login_session_menu.png) |
| PROMPIE-P04 | △ | O | P11 프로필 관리·완성도 70%·품질점수 93.1/100·본인인증 표시 확인. P5와 별개. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/01_profile_manage_before.png) |
| PROMPIE-P05 | △ | O | P10 기본 정보 화면 확인. 제안이력 가격정보 공개 설정과 레슨비용은 구분; 하위 수정 폼은 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/01_basic_before.png) |
| PROMPIE-P06 | △ | O | P10 프로필 제목 변경 입력·확인 버튼 직접 확인. P11과 별개. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/02_basic_title_typed.png) |
| PROMPIE-P19.2 | △ | O | 저장 완료 안내·90분 70,000원 및 비정상 시간당 환산 표시 확인. 서버 계산 오류 여부 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/07_price_saved.png) |
| PROMPIE-P20 | △ | O | FAQ 입력 및 삭제하기/저장하기 버튼 확인. FAQ 삭제 실행은 미관측. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/06_faq_reentered.png) |
| MULE-P01 | △ | O | 12/10 로그인 홈과 개인레슨 메뉴 확인. 홈→게시판 연속 전이·주소창 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/04_login_session.png) |
| MULE-P04.1 | △ | X | 기존 연결은 글쓰기 부모 화면으로 주소검색 UI 자체 미확보. 검색 열기·취소 보고는 유지. |
| HIPHOPPLAYA-P01 | X | O | H10 로그인 계정 메뉴 뒤 대표 홈 확인. 홍보 게시판까지 연속 경로 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphopplaya-mvp-20261210/04_login_session.png) |
| HIPHOPPLAYA-P01.1 | △ | O | 쪽지함·내가 쓴 글·로그아웃 메뉴 확인. 작성글 전체 조회는 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphopplaya-mvp-20261210/04_login_session.png) |
| HIPHOPPLAYA-P05 | △ | O | H10 빈 글쓰기 폼·카테고리·임시저장·글등록 표시 확인. H5와 별개. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphopplaya-mvp-20261210/01_write_empty.png) |
| HIPHOPPLAYA-P05.1 | △ | O | H10 글 옵션·구독 알림/검색엔진 노출 방지 선택 표시 및 임시저장 도구 확인. 실제 임시저장·옵션 효과 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphopplaya-mvp-20261210/05_review_before_submit.png) |
| HIPHOPLE-P01 | △ | X | 기존 연결은 글쓰기 화면 GNB만 보임. 대표 홈 스크린샷으로 사용하지 않음. |
| HIPHOPLE-P09 | △ | O | L10 회원 정보·일반 회원 Lv.1·이전 작성 글 표시 확인. 이 사례는 기존 계정; 가입일·다른 등급 조건 미확인. [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphople-mvp-20261210/04_login_member_info.png) |

## 원본 직접 열람 기록
| 직접 열람 원본(고정 커밋) | blob SHA | 관련 ID | 관측 범위 |
| --- | --- | --- | --- |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/04_login_account_menu.png) `kmong-mvp-20261210/04_login_account_menu.png` | 54900e453f65c9cb7ad5a732b9ac83c7ce633d86 | KMONG-P01, KMONG-P01.1 | K10 로그인 홈 및 전문가센터 메뉴 직접 확인. 첫 판매 준비 진행률 80%; 전문가 프로필 등록·전문가 인증 완료 표시. 프로필 자체 완성률 및 홈→관리 연속 전이는 미확인. / K10 계정 메뉴 열림·전문가센터 메뉴 확인. 클릭 이후 경로는 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/02_basic_title_changed.png) `kmong-mvp-20261210/02_basic_title_changed.png` | a96629ede2ad87ff90df1b88a8162398922c6190 | KMONG-P08.1 | 제목 변경 완료 표시 및 편집 화면만 확인. 제목 편집 팝업 원본은 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/02_title_reentered.png) `kmong-reentry-20261211/02_title_reentered.png` | 1da312c5fc836aba07302c5d1afb3df22061c76f | KMONG-P08.1 | K11 별도 제목 변경 완료 화면; 팝업 아님. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/03_detail_desc_meta_image.png) `kmong-reentry-20261211/03_detail_desc_meta_image.png` | 0de38570e0157890c96a50248f8d3aad5deb6021 | KMONG-P08.2 | K11 상세 정보의 이미지·동영상 영역 및 규격 UI 직접 확인. 전체 영역·서버 검증은 별도. K3/R05와 동일 실행 아님. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/04_detail_place.png) `kmong-reentry-20261211/04_detail_place.png` | 7b7bac0cc9f0de6b09da51bd4b245c6ce3e2e757 | KMONG-P08.2.1 | K11 오프라인 지역·상세주소 필수 안내 및 빈 주소 오류 UI 직접 확인. 온라인 분기 전체 및 저장 결과 미확인; K5OLD 별도. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/05_price_text.png) `kmong-reentry-20261211/05_price_text.png` | 35dea0810b24bf0f46aa492dc0d2d11343be0322 | KMONG-P08.3.1 | K11 3종 가격 패키지와 추가 가격 버튼 직접 확인. 펼친 옵션·저장 결과 미확인; K5OLD 별도. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/07_core_keyword_faq.png) `kmong-reentry-20261211/07_core_keyword_faq.png` | 706609feb97d10d7f03150a03fcf2d87de236f1d | KMONG-P08.4 | K11 키워드·FAQ·작업 전 요청사항 표시 확인. 저장 결과 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/03_career_modal_file_required.png) `taling-reentry-20261211/03_career_modal_file_required.png` | fc2ebdeff5e4986cb0677876702a7881ec16c70c | TALING-P04.1 | 이력 추가 팝업과 최대 10MB 안내 확인. 배경 이력(권장사항) 표시; 첨부의 서버 필수 제약 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/04_place_added.png) `taling-reentry-20261211/04_place_added.png` | 1be49cd0b48898de00308ccffa3aefb77ede56e9 | TALING-P04.2 | 장소 추가 결과 안내만 확인; 추가 팝업 자체 및 요청 원문 미확인. 주소값 재기재하지 않음. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/07_class_intro.png) `taling-reentry-20261211/07_class_intro.png` | 61adb6b9174e47fc0017e38129185de4f37a1f98 | TALING-P06.2 | 클래스 요약 및 상세 소개 화면 직접 확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/08_rounds_curriculum.png) `taling-reentry-20261211/08_rounds_curriculum.png` | 292367b4b5ffad9331ad21c9d086cc732af9ff44 | TALING-P06.3 | T11 회차·커리큘럼 및 첨부 UI 확인. T5OLD 관측과 별개; 회차 저장 전후 인과 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/10_etc_approval_tags.png) `taling-reentry-20261211/10_etc_approval_tags.png` | 744a2ebf85ed38e0e443c0921d0aed7ec0b06560 | TALING-P06.5 | 승인 메시지·태그·영상 영역 확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/11_notice.png) `taling-reentry-20261211/11_notice.png` | 2511033dc19be3943a8333898832cc91fde1bd6b | TALING-P06.6 | 공지사항 입력 영역 직접 확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/13_saved.png) `taling-reentry-20261211/13_saved.png` | 9c99c831560d8b164a394e64f1002930a229ec9b | TALING-P06.8 | 변경사항 저장 완료 안내·심사 제출 버튼 활성·임시 저장 상태 확인. 심사 제출 성공과 다름. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/taling-reentry-20261211/15_preview_top.png) `taling-reentry-20261211/15_preview_top.png` | 9f25d8b0e45f0c7dc2ad07a0e7f8ed9f365c54f3 | TALING-P07 | 클래스 미리보기 라벨·총 4회 180,000원·열린 일정 없음 확인. 실제 공개 클래스 아님. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/01_home.png) `01_home.png` | 8160fb0411d49ea283d219ee22416212e3022a04 | SOOMGO-P01 | 11/24 고수 모드 대표 홈 확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/02_user_menu.png) `02_user_menu.png` | f34ad6e492fc8c5f502c1b0cbd1ae8f5ec747bae | SOOMGO-P01.1 | 11/24 고수 계정 메뉴·고객전환 버튼 확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/03_customer_mode_home.png) `03_customer_mode_home.png` | 153a76c01284914667d0c36ac912d43528d273c0 | SOOMGO-P03 | 실제 고객 모드 받은 견적 화면. 기존 03_customer_home.png는 고수 GNB가 남은 홈이므로 고객 화면 근거에서 제외. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/03_customer_home.png) `03_customer_home.png` | 2f229851b6b731832970d3ad9957aad0776feaff | SOOMGO-P03 | 반증: 고객 홈 파일명과 달리 고수 GNB가 남은 화면. 고객 모드 확정 근거로 사용하지 않음. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/soomgo-mvp-20261210/02_intro_modal_open.png) `soomgo-mvp-20261210/02_intro_modal_open.png` | 0408c4495111c938f3f3c20d21a72d4af2ece296 | SOOMGO-P06.1 | S10 별도 사례의 내 소개 편집 팝업 확인. S11과 같은 실행으로 합치지 않음. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/16_location_settings.png) `16_location_settings.png` | 2229509bb804a8c83852ed343ae08506216ba629 | SOOMGO-P06.4 | 프로필 활동 지역 미설정·활동 가능 범위 안내만 확인. 편집 폼·저장 결과 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/16_location_settings_modal.png) `16_location_settings_modal.png` | d6a8e6e6508cbe592739eca51ae968a692e7768b | SOOMGO-P06.4 | 파일명과 달리 실제 모달 화면 아님; 프로필 준비 상태 표시. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/08_profile_services_page.png) `08_profile_services_page.png` | be689be21bd9605a8daa11c0eebb1b24fc7155a9 | SOOMGO-P07 | S24 제공 서비스 1개 및 연필·휴지통 아이콘 확인. 서비스 연결 해제의 실행·성공은 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/11_service_detail_configuration_full.png) `11_service_detail_configuration_full.png` | 740320916afd5c7af69ab0a6e88ba4364d2edf2c | SOOMGO-P08 | S24 미디 레슨 프로그램·목적 질문 및 저장 비활성 확인. 다른 레슨 질문·저장 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/soomgo-reentry-20261211/09_market_product_price.png) `soomgo-reentry-20261211/09_market_product_price.png` | b3217ebfe7c42e9c212ce6cad33e43d643fe1b52 | SOOMGO-P10 | 마켓 상품 가격·관리 목록 화면 확인. 레슨 제공 서비스 CRUD 포함 여부 보류. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/soomgo-reentry-20261211/10_smart_quote_entry.png) `soomgo-reentry-20261211/10_smart_quote_entry.png` | 2c6561b1bdaa5f9b5d13d13115a70ca685932866 | SOOMGO-P11 | 스마트견적 진입 화면 확인. 레슨 등록 CRUD 포함 여부 보류. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/04_login_session_menu.png) `prompie-mvp-20261210/04_login_session_menu.png` | 794a7523152f7e80ec37c971c5cb196e9ab3280c | PROMPIE-P01.1 | P10 별도 사례 내 프로필 수정 메뉴 및 의뢰인 전환 표시 확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/01_profile_manage_before.png) `prompie-reentry-20261211/01_profile_manage_before.png` | 46f74b504e506bd8b688e02ec4a8709ae2384a4f | PROMPIE-P04 | P11 프로필 관리·완성도 70%·품질점수 93.1/100·본인인증 표시 확인. P5와 별개. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/01_basic_before.png) `prompie-mvp-20261210/01_basic_before.png` | 684436ad7b59586b41e7c6dce4cea2bf66860c24 | PROMPIE-P05 | P10 기본 정보 화면 확인. 제안이력 가격정보 공개 설정과 레슨비용은 구분; 하위 수정 폼은 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/02_basic_title_typed.png) `prompie-mvp-20261210/02_basic_title_typed.png` | 030213d7050ad91d50bfbf2d1f35bffd86aef02b | PROMPIE-P06 | P10 프로필 제목 변경 입력·확인 버튼 직접 확인. P11과 별개. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/07_price_saved.png) `prompie-mvp-20261210/07_price_saved.png` | 6584a37915deb2d3ba5936c48d56ee48bfa60717 | PROMPIE-P19.2 | 저장 완료 안내·90분 70,000원 및 비정상 시간당 환산 표시 확인. 서버 계산 오류 여부 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/06_faq_reentered.png) `prompie-reentry-20261211/06_faq_reentered.png` | 37e3c0b194076f94cbf1b4086258837198a20cae | PROMPIE-P20 | FAQ 입력 및 삭제하기/저장하기 버튼 확인. FAQ 삭제 실행은 미관측. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/04_login_session.png) `mule-mvp-20261210/04_login_session.png` | 0aac68d49fa4d56955e5ea189fadf4adcb018280 | MULE-P01 | 12/10 로그인 홈과 개인레슨 메뉴 확인. 홈→게시판 연속 전이·주소창 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphopplaya-mvp-20261210/04_login_session.png) `hiphopplaya-mvp-20261210/04_login_session.png` | a04e163a931150f355d5b181a13c1164c8f0116b | HIPHOPPLAYA-P01, HIPHOPPLAYA-P01.1 | H10 로그인 계정 메뉴 뒤 대표 홈 확인. 홍보 게시판까지 연속 경로 미확인. / 쪽지함·내가 쓴 글·로그아웃 메뉴 확인. 작성글 전체 조회는 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphopplaya-mvp-20261210/01_write_empty.png) `hiphopplaya-mvp-20261210/01_write_empty.png` | b66c20e3e6304149d8e060ba9faeb366e1aed075 | HIPHOPPLAYA-P05 | H10 빈 글쓰기 폼·카테고리·임시저장·글등록 표시 확인. H5와 별개. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphopplaya-mvp-20261210/05_review_before_submit.png) `hiphopplaya-mvp-20261210/05_review_before_submit.png` | 56220663540e2817731d1f901d91e291fa6fdc4d | HIPHOPPLAYA-P05.1 | H10 글 옵션·구독 알림/검색엔진 노출 방지 선택 표시 및 임시저장 도구 확인. 실제 임시저장·옵션 효과 미확인. |
| [원본](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphople-mvp-20261210/04_login_member_info.png) `hiphople-mvp-20261210/04_login_member_info.png` | 271da7f3ceb9f5ade61a078969148c52d7357d39 | HIPHOPLE-P09 | L10 회원 정보·일반 회원 Lv.1·이전 작성 글 표시 확인. 이 사례는 기존 계정; 가입일·다른 등급 조건 미확인. |

## 구조·용어·사례 수정
- KMONG-P01/K10: 80%는 첫 판매 준비 진행률. 프로필 전체 완성도와 혼동 금지. 기존 전문가의 인증/프로필 등록 완료 표시는 확인; 신규 전문가 준비 경로와 분리.
- TALING-P04.1: 이력 추가 팝업에서 권장사항 표시 확인. 모든 클래스의 이력 필수 또는 첨부 서버 필수로 확정하지 않음.
- TALING-P06.8/P07: 저장 완료와 미리보기는 심사 제출 및 공개 성공과 별개.
- SOOMGO-P03: 03_customer_home.png는 실제 고객 모드 근거가 아니고 03_customer_mode_home.png에서 받은 견적을 확인. SOOMGO-P06.4는 파일명과 달리 활동 지역 편집 모달이 아님. 제공 서비스 휴지통 아이콘은 삭제 성공과 별개. 마켓/스마트견적 범위는 보류.
- PROMPIE-P04/P05: P11 완성도 70%와 품질점수 93.1을 별개로 기록. 기본 가격정보 공개 설정과 레슨비용을 분리. 가격의 비정상 환산 표시가 서버 계산 결함임은 미확인.
- MULE/HIPHOPPLAYA/HIPHOPLE: 홈 또는 회원 화면 확인과 실제 CRUD 전이를 분리. 힙합LE 기존 작성 글 표시를 확인했으나 신규/삭제 후 동일 ID 재조회 입증 아님.
- 다른 계정/시점의 화면을 한 번의 연속 실행으로 합치지 않는다. 화면 자체가 없는 경우 부모 화면·결과·버튼만으로 O를 부여하지 않는다.

## 검증 제한 및 공유
전체 MP4 영상의 재생 구간 전수 검증, HTML 전체 DOM JS 실제 Request/Response 원문 재확보는 미수행. 37장 재열람 외의 스크린샷은 기존 판정 유지, STEP06에서 미재판독 자료를 다시 대조한다. 실제 저장/삭제 요청 실행 및 계정·권한 변경 금지. 원본 저장소가 공개 상태이므로 화면 내 개인정보/식별값의 가림 상태를 별도 사람 검토할 필요가 있다. 새 원본 이미지나 개인 데이터·인증정보는 이 제출에 복제하지 않고 기존 고정 링크만 사용한다.
이번 검증 분류 세부 기준은 보수적 작업 규칙이며 최종 R01 승인이 아님. 원본 데이터의 영구 부재 확정도 아님.

## 제출본
- [페이지 체크리스트](2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md)
- [근거 색인](2026-12-14_R03_EVIDENCE-INDEX.md)
- [STEP06 재확인 목록](2026-12-14_R03_STEP06-RECHECK.md)
