# TASK-063 크몽 실제 규격과 MOCK 차이

- 조사 기준 2026-12-04 KST · 연구 기준 `205d87a34fa706a8f9ca3990c7e0c07f541791e8` · R03 인계 후보 `0b81d5c5b86198d7910f6c287f50360eb708c5ae`
- 12월 2일 실제 관측은 PC의 기존 오프라인 개인 보컬 레슨 1건(패키지 사용)이다. 화면 문구·기존 표시값을 관측했고, 계정 보유자가 해당 상품을 심사에 제출한 이력은 없다고 확인했다.
- 이 기록은 R02·R03·R04에 전달하는 조사 근거다. 담당 간 직접 합의와 실서비스 실행 승인은 별도로 기록한다.

| 확인한 차이 | 구현 담당자에게 전달할 사항 |
| --- | --- |
| 실제 편집 화면에는 VAT 포함 최소 5,000원·1,000원 단위가 표시된다. MOCK 프로필은 0원 이상의 정수를 허용한다. | **R02/R03 · IF-04/05** 준비 규격과 대상 사전 확인에 최소·간격을 독립 항목으로 유지한다. 0/4,999/5,000/5,500/6,000은 경계 시험 후보로 두고, 5,000·1,000원 규칙의 카테고리 적용 범위와 저장 결과를 확인한다. |
| 실제 제목 안내는 10~30자와 허용 특수문자 `: + - # / . ( )`를 표시한다. MOCK은 길이만 검사한다. 회당 120분, 2·4·6회, 작업 7일, 수정 0회는 실제 표시 샘플이다. MOCK의 30~540분 15분 간격, 작업 1~90일, 수정 0~15회 등은 고정 fixture 범위다. | **R02/R03/R04 · IF-04/05** 표시 제약과 서버 확정 제약에 각각 출처를 둔다. 공백·한글 정규화·전체 선택지·실제 거부 문구는 권한 있는 관찰 후 추가한다. |
| 실제 PC는 기본·상세 2단계, 임시 저장·복원 가능. 관측한 오프라인에는 지역·상세 지역·상세주소 필수 표기가 있다. MOCK K1~K7은 합성 작업 순서로, 세 패키지와 메인 이미지 중심이다. 실화면에는 별도 상세 이미지와 동영상도 있다. | **R02/R04 · IF-04/05** 카테고리·진행 방식·패키지 사용 여부에 따른 필수값을 분리한다. 온라인·패키지 미사용 필드의 활성/필수 여부와 상세 첨부 규격은 해당 분기 근거를 확보한다. R03의 통합 시험은 MOCK 계약대로 유지한다. |
| 실제 목록에는 ‘승인 전’과 임시 저장 시각이 함께 보였고, 목록 번호와 편집 URL 번호가 일치했다. MOCK K7은 합성 슬롯으로 접수 증거를 반환한다. 실제 접수 키·목록 번호 유지·공개 URL 대응은 미확인이다. | **R03/R04 · IF-05/06/08** 임시 저장, 접수, 승인, 공개, 변경의 실제 반영을 별개의 관측으로 표시한다. 제출 응답 유실이나 접수 근거 부족 시 같은 제출을 잠근 뒤 읽기 전용으로 대조한다. 공개 URL은 같은 대상임이 확인될 때 연결한다. |
| 공식 공지는 계정당 판매중+승인대기 최대 100개, 신규 승인 요청 0~24시 5개, 임시 저장 후 30일 삭제를 명시한다. 판매중 일반 수정의 선노출과 동영상의 승인 후 반영, 판매 재개 재심사도 안내한다. | **R02/R03/R04 · IF-04/05/08** 입력 오류와 계정 한도·생명주기·심사를 분리한다. 동일 변경 내 부분 반영과 재개를 구별한다. 제한 도달 문구 및 시각 경계는 실제 검증 대기다. |
| 카테고리 전문 FAQ는 미제출 임시 저장 중 상위 분류 변경 허용, 제출 이력부터 잠금이라고 안내한다. 일반 등록 FAQ는 ‘저장’ 후 변경 불가라고 표현한다. | **R02/R04 · IF-04/05** 문구 차이를 유지한다. 미제출 초안과 제출 이력 상품 각각에서 상위·하위·3차 변경과 종속 입력값 보존 여부를 확인하기 전 자동 변경을 열지 않는다. |

## 서비스 설명·카테고리·이미지 비교

실화면 근거는 기존 미제출 PC 보컬 레슨의 편집 기록 `K17`·`DEC2-K`다. R03 통합 브랜치는 12월 4일 조회한 `3796dcf65767afb1bd10d666970541fcde458421`로 고정했다. 공개 전문가센터 안내와 로컬 MOCK 검증 결과를 함께 대조했다. 실서비스의 저장·제출·업로드 수락 여부는 확인 대기다. [TASK-057 크몽 화면 근거](kmong-db-research.json) · [TASK-063 검증표](task-063-platform-transition-research-20261204.json)

| 항목 | 실제 화면 및 공식 안내 | R03 MOCK | 미확인 및 인계 |
| --- | --- | --- | --- |
| 서비스 설명 `PL01-F03` | 서식 편집기에 필수 표시, 최소 100자 안내, 20,000자 카운터가 보였다. 공식 가이드는 금지 키워드, 근거 없는 홍보 표현, 외부 연락처 제한도 안내한다. [크몽 용역 서비스 등록 가이드](https://kmong.com/support/expert-center/posts/754) | 준비 스키마·어댑터·합성 폼의 수치가 모두 100~20,000자다. 어댑터는 문자열의 길이를 그대로 세며, 합성 폼은 CRLF를 LF로 바꾼 뒤 센다. 합성 폼은 공백 100자도 길이 검사를 통과시킨다. 이 설명 검사에는 서식 제거와 크몽 콘텐츠 정책 판정이 들어 있지 않다. [준비 스키마](https://github.com/ik-e/chaja-you/blob/3796dcf65767afb1bd10d666970541fcde458421/docs/artifacts/design/lesson-registration-20261124/platform-profiles-v2.json#L336) · [어댑터 검사](https://github.com/ik-e/chaja-you/blob/3796dcf65767afb1bd10d666970541fcde458421/product/lesson-registration/src/lesson_registration/platforms/kmong/profile.py#L58) · [합성 폼 검사](https://github.com/ik-e/chaja-you/blob/3796dcf65767afb1bd10d666970541fcde458421/product/lesson-registration/fixtures/platforms/kmong/mock_kmong.py#L102) | **R02/R03 · IF-04/05.** 실제 편집기의 공백·줄바꿈·서식·유니코드 계산 방식과 저장/제출 검사를 확인한다. 일반 텍스트 99·100·20,000·20,001자, 공백만 넣은 본문, 동일한 표시 본문에 서식을 넣은 경우를 비교 후보로 둔다. |
| 카테고리 `PL01-F02` | 편집 화면에는 **취미 레슨 → 보컬·랩 레슨 → 보컬 레슨**과 변경 버튼이 표시됐다. 공식 가이드는 분류별 양식 변경과 제목 기반 추천을 안내한다. 임시저장 후 상위 카테고리를 바꿀 수 있다는 전문 FAQ와, 저장 후 바꿀 수 없다는 일반 FAQ의 문구 차이가 남아 있다. [등록 가이드](https://kmong.com/support/expert-center/posts/754) · [카테고리 변경 FAQ](https://kmong.com/support/expert-center/posts/679) · [등록 FAQ](https://kmong.com/support/expert-center/posts/677) | 준비 스키마는 비어 있지 않은 ID 배열을 요구한다. 합성 폼은 단일 선택에서 `lesson > music > vocal_mock`, `lesson > music > rap_mock` 두 경로만 통과시킨다. 다른 경로는 배열 형식이 유효해도 합성 폼이 거절한다. 이 화면은 실제 카테고리 추천이나 제출 이력별 변경 제한을 검증할 수 없다. [준비 스키마](https://github.com/ik-e/chaja-you/blob/3796dcf65767afb1bd10d666970541fcde458421/docs/artifacts/design/lesson-registration-20261124/platform-profiles-v2.json#L329) · [합성 선택지와 검사](https://github.com/ik-e/chaja-you/blob/3796dcf65767afb1bd10d666970541fcde458421/product/lesson-registration/fixtures/platforms/kmong/mock_kmong.py#L109) | **R02/R03/R04 · IF-04/05.** 실제 선택지와 플랫폼 ID 매핑, 미제출·제출 이력·판매 중지별 변경 가능 범위, 카테고리를 바꿀 때 필수 입력 및 기존 값의 유지·초기화를 확인한다. |
| 메인 이미지 `PL01-F26` | 필수 1~4장, 652×488px, PNG·JPG 및 순서 변경 안내를 관측했다. 공식 제작 안내는 4:3·652×488을 제시하며, 별도 FAQ는 4:3 권장과 최소 652×488을 안내한다. 같은 비율의 더 큰 파일을 수락하는지는 안내만으로 판정할 수 없다. [메인 이미지 제작 가이드](https://kmong.com/support/expert-center/posts/752) · [이미지·제목 FAQ](https://kmong.com/support/expert-center/posts/683) · [등록 화면 개편 안내](https://kmong.com/support/expert-center/posts/580) | 1~4장, PNG/JPEG와 **정확히** 652×488을 요구한다. 합성 업로드는 파일 헤더에서 형식·치수를 검사하므로 1304×976도 거절한다. 12 MiB는 합성 서버의 전체 요청 본문 상한이다. 준비 단계는 자산 ID·해시 일치와 사용권 확인도 검사한다. [어댑터 이미지 검사](https://github.com/ik-e/chaja-you/blob/3796dcf65767afb1bd10d666970541fcde458421/product/lesson-registration/src/lesson_registration/platforms/kmong/profile.py#L105) · [합성 업로드 검사](https://github.com/ik-e/chaja-you/blob/3796dcf65767afb1bd10d666970541fcde458421/product/lesson-registration/fixtures/platforms/kmong/mock_kmong.py#L164) · [요청 본문 검사](https://github.com/ik-e/chaja-you/blob/3796dcf65767afb1bd10d666970541fcde458421/product/lesson-registration/fixtures/platforms/kmong/mock_kmong.py#L284) | **R02/R03 · IF-04/05.** 실서비스의 정확 크기와 최소 크기 적용, 큰 4:3 이미지의 자르기·리사이즈, 파일당·전체 용량, 확장자와 실제 형식 판단, 순서 저장 결과를 확인한다. |
| 상세 이미지 `PL01-F27` | 별도 첨부란에 필수 표시는 없었고, 최대 9장, 가로 652~2,000px, 세로 3,000px 이하, PNG·JPG·GIF가 안내됐다. [TASK-057 이미지 관측](kmong-db-research.json) | 현행 프로필은 메인 이미지 경로만 실행하고 상세 이미지는 MVP 밖으로 명시한다. 상세 이미지를 메인 이미지로 전달하면 별도 용도와 해당 규격을 보존할 수 없다. [MOCK 프로필 범위](https://github.com/ik-e/chaja-you/blob/3796dcf65767afb1bd10d666970541fcde458421/docs/artifacts/design/lesson-registration-20261124/platform-profiles-v2.json#L680) | **R02/R03/R04 · IF-04/05.** 상세 이미지의 공란 허용, 9·10장 경계, 픽셀·용량 제한, 움직이는 GIF 처리와 저장·공개 결과를 확인한다. |

로컬 합성 검증기에서 설명 99·100·20,000·20,001자와 공백·CRLF, 보컬·랩 경로 및 목록 밖 경로, 메인 이미지 0·1·4·5장과 2배 크기·GIF를 확인했다. 이 결과는 고정 커밋의 검증기 동작 범위다.

12월 2일 고정 PoC(기반 `089b8a4`, adapter `52fe040`, remote `cdaf044`)에서 응답 유실 시 총 제출 POST 1건·추가 제출 0건을 두 경로에서 기록했다. 독립 접수 GET은 어댑터 경로 1건으로 확인, 이전 브라우저 통합 경로 0건이었다. R03 후보의 실제 통합 재시험이나 크몽 실서비스 재조회 결과로 사용하지 않는다.

공식 자료는 [등록](https://kmong.com/support/expert-center/posts/677), [편집 화면](https://kmong.com/support/expert-center/posts/580), [편집·중단·삭제](https://kmong.com/support/expert-center/posts/680), [등록 한도](https://kmong.com/support/expert-center/posts/817), [카테고리 변경](https://kmong.com/support/expert-center/posts/679)을 12월 4일 다시 열람했다. MOCK은 [R03 고정 프로필](https://github.com/ik-e/chaja-you/blob/0b81d5c5b86198d7910f6c287f50360eb708c5ae/product/lesson-registration/src/lesson_registration/platforms/kmong/profile.py)과 [fixture 설명](https://github.com/ik-e/chaja-you/blob/0b81d5c5b86198d7910f6c287f50360eb708c5ae/product/lesson-registration/fixtures/platforms/kmong/README.md)을 읽어 대조했다. 실제 접수·권한·세션 만료/폐기·공식 대행/자동화 범위는 운영사 또는 승인된 관찰로 확인한다.

## 실제 최초 등록 준비 · 프로그램 입력 허용 범위

2026-12-04 KST 당시 공개 공식 자료 조사와 실행 판단. 이후 적용은 12월 5일 중간점검을 참조한다. 검토 대상은 인증된 전문가가 본인 PC 브라우저에서 직접 로그인한 뒤, 외부 프로그램이 새 서비스 1건의 등록 폼을 채우고, 전문가가 내용과 이미지를 검토한 뒤 직접 최초 심사를 한 번 요청하는 방식이다. 공개 자료에서는 이 방식의 허용 여부를 확인할 수 없어 **실서비스 실행은 HOLD**로 둔다. 텍스트·선택 필드 자동 입력과 첨부파일 업로드는 운영사에 각각 확인한다.

| 공식 근거 | 확인 내용 |
| --- | --- |
| [현행 서비스 이용약관 2026.01.28 제12조](https://kmong.com/support/customer-center/posts/179) · [서비스 운영정책 2025.06.25 ‘시스템 악용’](https://kmong.com/support/customer-center/posts/229) | 서비스 운영에 지장을 주거나 줄 우려가 있는 행위와 시스템의 목적·방법을 벗어난 이용을 금지한다. 본인 세션에서 한 건의 폼을 자동으로 채우고 직접 제출하는 경우의 적용 기준은 명시하지 않는다. |
| [현행 판매 이용약관 2026.02.05 제7조](https://kmong.com/support/customer-center/posts/189) · [용역 서비스 등록 가이드](https://kmong.com/support/expert-center/posts/754) · [서비스 등록 FAQ](https://kmong.com/support/expert-center/posts/677) | 전문가 인증·프로필 준비, PC 등록 화면, 정보의 정확한 기재, 임시 저장 버튼, 제출 후 검토·승인·노출 절차를 안내한다. 외부 프로그램의 폼 입력이나 판매 등록용 공식 인터페이스를 허용하는 안내는 이 자료에서 확인하지 못했다. |
| [2020.03.13 구 서비스 이용약관 제20조](https://kmong.com/support/customer-center/posts/167) · [2026.09.11 매크로 거래 안내](https://kmong.com/support/customer-center/posts/801) | 구 약관은 미승인 시스템으로 무단 접속해 자동 등록하는 방식을 명시적으로 금지했다. 매크로 안내는 부정거래·부정이용 목적의 프로그램 거래를 다룬다. 두 자료로 현행 폼 입력 보조의 허용 여부를 확정할 수 없다. |

**운영사에 확인할 질문**

> 인증된 전문가가 본인 PC에서 크몽에 직접 로그인한 상태로, 로컬 프로그램이 PC 웹의 신규 용역 서비스 1건에 제목·설명·카테고리·가격을 입력해도 되나요? 프로그램은 로그인 정보를 수집하거나 공유하지 않으며, 임시 저장·심사 제출 버튼을 누르지 않습니다. 최종 심사 제출은 전문가가 내용을 검토한 뒤 직접 한 번 진행합니다. 이미지 첨부를 프로그램이 수행하는 경우에도 허용되는지, 가능한 도구나 방식과 필요한 사전 승인 절차가 있으면 알려 주세요.

운영사 회신을 받으면 답변 날짜·문의 번호·허용 동작·조건을 기록한다. 문의 경로는 공식 고객센터의 **문의 등록**이다. [크몽 고객센터](https://kmong.com/support/customer-center/categories/3)

**R03 확인 항목**

- 로컬 환경에서 입력 단계가 임시 저장·심사 제출을 일으키지 않고 기존 상품을 수정하지 않는지 확인한다. 실제 크몽은 등록 화면 진입·값 입력·이미지 첨부 시 초안 생성이나 서버 저장이 일어나는지 미확인이다. 공식 FAQ는 버튼을 통한 임시 저장을 안내한다.
- 실서비스 허용 범위와 팀 실행 조건을 충족한 뒤 계정 소유자가 최종 내용을 검토하고 한 번 제출한다. 동일 대상 번호와 심사 접수 근거를 내 서비스 목록이나 알림에서 확인한다. 접수 결과가 불명확하면 같은 대상을 재조회하고 추가 제출을 보류한다. 심사 접수·승인·공개는 별도 관측으로 기록한다.

## 12월 5일 중간점검 · 실험 가능성 재검토

[팀 중간점검 체크리스트](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/artifacts/planning/lesson-registration-20261130/R01/mvp-midcheck-20261204/TEAM-CHECKLIST.md#r05--6개-세부-확인)의 RES-01~06을 기존 조사와 대조했다. R05는 조사 근거를 연결하고, R03은 위임된 크몽 통합·시험과 실험 준비를 담당한다.

| 항목 | 재사용할 근거 및 남은 확인 |
| --- | --- |
| RES-01 · 제목·가격 | `DEC2-K`와 `PL01-F01`·`PL01-F04`의 실제 입력 안내를 사용한다. R03 `87c52653`의 KM-T02b에서 `1:1`·`일대일` 모두 MOCK 접수·독립 조회가 일치했다. 실제 저장·심사 수락과 가격 경계는 미확인이다. [R03 시험](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md#km-t02b-mock-제목-콜론-허용-후-재시험) |
| RES-02 · 등록 필드 | 위의 설명·카테고리·이미지 대조와 `PL01` 요금제·기간·지역 규칙을 연결한다. 실제 단일·이중 요금제와 확정된 공개 범위·첨부 수락은 추가 근거가 필요하다. |
| RES-03 · 접수와 재조회 | 실제 미제출 초안에서도 `승인 전`이 표시됐다. MOCK은 KM-T07·07b에서 응답 유실 후 1건만 제출했고, 조회 성공이면 접수 확인·조회 실패면 결과 불명을 유지했다. 실제 접수·상품 번호 유지·공개 상세는 미확인이다. [R03 시험](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) |
| RES-04 · 권한과 위험 | 12월 4일 `HOLD`는 당시 공개 근거와 실행 상태다. 현행 기준에서는 공식 허용 미확인, 명시적 제한, 사용자 위임, 기술적 가능성과 실제 실행 결정을 구분해 `ASSESS`로 검토한다. 크몽 회신은 확보할 수 있는 근거 중 하나다. 신규 실서비스 접속·자동 입력·저장·첨부·제출에는 현행 R01 실행 결정 범위를 적용한다. [R01 변경 기준](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/human/responses/HRESP-20261204-05_experiment-oriented-judgment.md) |
| RES-05·06 · 후속 조사 | TASK-063 검증표의 28개 부분확인 및 기존 단일 표본을 사용한다. 이번 점검의 P0 항목은 RES-01~04다. [TASK-063 검증표](task-063-platform-transition-research-20261204.json) |

**우선 검토할 실험**은 판매 가능한 레슨 1건에 대해 R03이 로컬에서 자동 입력 단계가 임의 저장·제출이나 다른 상품 변경을 일으키지 않는지 기존 근거와 변경분으로 점검하는 것이다. 필요시 로컬에서 변경된 부분만 추가 시험한다. 실제 환경 후보는 본인 계정·권리 확인 자산을 기준으로 폼 열람, 텍스트·선택 필드 입력, 이미지 업로드, 심사 제출을 나눠 평가한다. 입력이나 첨부에서 서버 저장 가능성을 배제할 수 없으면 별도 효과로 다룬다. 실제 실행 범위가 정해지면 계정 소유자 직접 제출 1회, 동일 상품의 접수 근거 재조회, 불명 시 재제출 중단을 기준으로 삼는다. 실제 접수 근거가 없으면 목록의 `승인 전`을 제출 성공으로 판정할 수 없다.
