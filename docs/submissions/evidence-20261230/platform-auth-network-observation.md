# 외부 플랫폼 인증·네트워크 실측 (2026-12-30 KST)

## 검증 범위
AWS 개발 배포 release 7346c2ec06d13883edde76f521d2fbc0c80ade4c. 실제 요청은 승인받은 정상 사용자 조회·로그인에 한정. 힙합플레이야·힙합LE AWS 새 요청 없음. 외부 등록·수정·삭제·결제 없음. 로그인 자격증명/쿠키 값/헤더/응답 본문/계정 식별자 미수록. 로컬과 원격 세션은 독립적이다.

## 크몽 만료 후 비교
- 08:41 AWS 인증 후 등록물 조회 확인. 09:06 쿠키 만료 메타데이터에서 09:41 만료 2개와 더 긴 수명 쿠키 8개 관측. 쿠키의 실제 역할은 미확정.
- 09:47 단일 사용자 재조회. /health, /ready 200 및 일치 release. 워커 시작 2026-12-29T23:29:39.531137067Z와 container identity 동일 (동일 브라우저 context의 연속성까지는 증명하지 않음).
- AWS HTTP trace 116 request ID, 339 events, 파싱 오류 0; dropped 0. SSM command fc65ec38-43a6-4cad-b5a3-1b07aba11241.
- GET kmong.com/my-gigs 307 × 3 (245, 76, 123ms)
- POST kid.kmong.com/api/authentication/v1/refresh × 3: auth_candidate, guard blocked method_not_read, failed (16, 16, 15ms). 외부 응답 없음.
- GET kid.kmong.com/ × 3: auth_candidate, guard blocked host_outside_scope.
- GET api.kmong.com/:redacted/user/v1/users/me 401 (171ms). GET kmong.com/api/user/v3/me 204.
- UI 로그인 필요, 로그인 취소 성공 및 08:41 기존 확인값 유지. 새 로그인 창 열지 않음.
- 09:49 로컬 Edge 정상 1회: GET kmong.com/my-gigs 307 (155ms), auth-refreshing document 200 (119ms), POST kid.kmong.com/api/authentication/v1/refresh 202 (255ms), GET kmong.com/my-gigs 200 (580ms), 내 서비스 목록 표시. 같은 refresh 요청에 AWS guard가 개입해 차단한다는 차이 직접 관측. 세션 만료의 정확한 정책·실제 AWS 예외 적용 후 갱신 성공률은 미검증.
- 권장: 브라우저가 정상 동작 중 발생시킨 정확한 갱신 요청만, 사용자 승인/보관 동의·전경 조회·계정 격리 조건에서 검토; 일반 POST·쓰기·로그아웃·강제/예약 갱신은 허용하지 않는다.

## 기타 로컬 Edge
| 플랫폼 | 정상 조회 | 네트워크 및 인증 관측 |
|---|---|---|
| 숨고 | GET /profile/services 200 338ms | POST /api2/auth/web-token 201 2회(61/64ms), /v1/accounts/web-socket/token 201 73ms. 토큰 갱신 여부 미확정. AWS에서는 동일 POST 차단에도 조회 성공. |
| 프람피 | 보호된 커리큘럼 GET 200 153ms | 같은 호스트 POST 0. AWS 이전 조회 302 로그인, passkey begin POST 차단. 갱신 요청은 미관측. |
| 뮬 | GET /bbs/info/lesson 200 210ms | 기존 인증, 로그아웃 표시. POST /api/getZipcode 200 84ms, /api/getPushCount 200 118ms. |
| 힙합플레이야 | GET / 200 83/120ms | 사용자가 로그인, POST /g2/bbs/login_check.php 200 84ms, 로그아웃 메뉴 확인. 알림 POST 200. |
| 힙합LE | GET /market 200 611ms | 사용자가 로그인, POST / 302 520ms, 마이페이지/로그아웃 메뉴 확인. |

## 뮬 본인 작성글 (09:50)
마이뮬 > 내글보기 GET /mymule/mybbs 200 90ms. 초기 나의 글(0)은 미조회 표시. 나의 글의 조회 버튼 클릭 후 26개, 첫 10행, 개인레슨 1행 확인. 다른 게시판 및 프리미엄 결제내역은 제외 대상. 페이지 더보기 존재하나 후속 페이지는 아직 관측하지 않음. 정상 브라우저 POST /api/getMyBbs, /api/getMyBbsCount 각 200. 현재 V2 속 DB reference에 본인 글 영역/행/펼치기 selector는 존재, 개발 QA READ 허용 정책에 뮬 누락, 기본 READ guard는 POST 차단. 본인 목록만 좁게 조회하고 count에 미달 시 PARTIAL, 정보 손실 가능한 게시글 역변환 금지, 외부 쓰기 미실행.

## 힙합플레이야·힙합LE 과거 접근 실패
AWS W02 #1553 HTTP 429, #1559 HTTP 403 (로그인 화면 전에 document navigation 실패); 당시 프록시 CONNECT 200 관측. 현재 신규 워커에는 두 플랫폼 trace 0 (원래 실패가 새 관측 배포 이전), 이전 컨테이너/과거 응답 헤더의 전체 증거 없음. 현재 egress proxy exact hostname 설정에 hiphopplaya.com, hiphople.com, www.mule.co.kr, kid.kmong.com 모두 있음 (SSM f4ad56df-f05d-4da3-91cb-7eea3db92a01). 기본 허용 리스트 누락은 관측되지 않지만 과거 원인이나 특정 접근 정책/IP 차단으로 단정하지 않음. AWS D8 경로는 힙합플레이야 홍보 게시판, 힙합LE 레슨 카테고리이며 로컬 홈페이지·시장 경로와 다름; 동일 경로 비교 및 정책 확인이 필요. 새 AWS 요청 없음.

- 추가 확인: 로컬 갱신 시작 문서의 정확한 경로는 https://kmong.com/auth-refreshing, HTTP 200 (쿼리 제외).

## 09:58 동일 경로 로컬 비교 (추가 승인 후)
- 힙합플레이야 GET https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise: 문서 200, 83ms/96ms (한 번 직접 주소 탐색에서 두 DevTools 문서 기록). 홍보 게시판 정상 표시.
- 힙합LE GET https://hiphople.com/market/category/27718911: 문서 200, 661ms, 레슨 카테고리 정상 표시.
- 각각 직접 정상 조회 1회만 수행. AWS 추가 요청 없음. URL 자체의 정상 동작 및 로컬과 AWS 결과 차이 확인. 시점·브라우저·세션·네트워크가 서로 다르므로 IP나 구체적인 외부 차단 정책 단정 불가.

## 10:01 추가 실행·정책 관측
- 뮬 내글보기 현재 표시에 운영사 동의 없는 크롤링(스크래핑) 등 자동수집 금지 문구가 확인됨. 외부 자동수집 운영/실계정 자동 QA는 공식 허용 근거 확보 전 보류. 로컬 합성 데이터 시험만 계속.
- 정확 배포 Git tree의 별도 로컬 복사본에 뮬 READ 패치 적용, 백엔드 72/72 통과(8.44초). 뮬 실제 자동 조회·기존 컨테이너 변경 없음.
- 같은 복사본에 조회 실패 UI 패치 적용. Node 단위 167/167, 로컬 Headless Chrome의 플랫폼 E2E 27/27 통과(34.9초). 모두 fixture 기반, 실제 외부 플랫폼 요청 없음.
- 크몽 합성 Chromium 시험: 202 갱신 정상 및 3xx 차단 제어 중 성공, 그러나 네이티브 CDP 응답 인터셉터 연결 탈락시 307로 잘못된 목표 POST 전달 가능. 사용 금지. route.fetch(max_redirects=0,max_retries=0) 방식은 3xx 대상 요청 0, 202 cookie/readback 성공이지만 기존 PAC는 네트워크 격리를 적용하지 못함. 명시적 Playwright proxy 사용하는 loopback HTTP fixture에서 차단 proxy 0건, 허용 proxy 정확히 1건, 리디렉션 목적지 0건 확인. 운영 HTTPS/CONNECT 격리 및 정책 검토가 나머지 필수 검증; 어떠한 실환경 인증 예외도 아직 적용하지 않음.
- 사용자가 #1015219 삭제 QA를 갱신 보완 후로 미루도록 선택. 원본 등록물 그대로 유지.

## 10:05–10:10 사용자 위임형 범위 및 로컬 준비
- 사용자 재확인: 본인 계정의 위임 업무만 처리, 사용자 요청 시 본인 작성글의 개인레슨만 조회. 일반 게시판 수집·백그라운드 자동수집·쓰기 제외. 공식 사이트 정책의 운영 적용 허용 범위는 별도 확인 필요.
- 로컬 기존 DB는 계정·레슨·플랫폼·작업 0건. 기존 DB/S3 컨테이너 ID와 볼륨을 유지하며 앱/worker/frontend만 격리 시험 코드로 변경. 기존 worker read-only와 API readiness 요구가 충돌해 read-only workbench에 한해 worker read_only=True를 확인하고 모든 write_admission 거부하는 별도 분기 추가. 백엔드 회귀 92/92 성공, local /health /ready frontend 모두 HTTP 200. 플랫폼 V14/V4/V3/V2/V3/V3 seed 6개. DB의 Mule V2 READ supported, CREATE/UPDATE/DELETE/IMPORT unsupported, worker read-only True, API write-admission False. 사용자 로컬 로그인 대기.
- 크몽 후보 패치는 동의·정확한 작업 및 소유 컨텍스트·단일 refresh 엔드포인트·명시적 프록시 조건을 요구하고 기본 OFF. Chrome 합성 HTTPS 5/5; 별도로 기존 Linux Browser Worker 이미지에서 --rm --network none 격리 합성 HTTPS 실제 5/5. 202 정상 조회, 307/308 목표 POST 0, PAC 장애 wire 0, explicit proxy 장애 auth POST 0. 실제 크몽 요청 없음. TLS 자체 서명 인증서 허용은 오직 합성 fixture, 운영 TLS 검증 변경 없음.
- AWS SSM read-only topology: worker 1개 internal Docker 네트워크(browser-rpc), cap drop ALL, privileged=false, read-only FS, host-network=false; egress proxy만 internal + 전용 outbound bridge; API 별도 api-egress. kid.kmong.com exact allowlist 존재. Dev flag 실제 활성화 전 최종 code review/CI 필요.

## 10:15–10:22 통합 시험
- 크몽 v2 + 뮬 READ + 조회 실패 UI의 3개 변경 통합. 백엔드 관련 126/126, 로컬 배포 설정 7/7 통과. AWS 갱신 기능은 기본 OFF이며 개발 셀의 명시적 프록시 검증/승인 두 플래그 모두 true일 때만 활성화할 수 있음.
- 동일 Linux Worker image, network none 합성 HTTPS 9/9: 202 정상, 307/308 목적지 미도달, 401/403/500 중단, TLS 미신뢰·PAC 및 명시적 프록시 장애 시 갱신 요청 0. 실제 플랫폼 호출 0.
- 동일 Linux Worker image, network none 뮬 합성 DOM 5/5: 26개 행/개인레슨 3개만 CONFIRMED, 중복 PARTIAL, 307 UNKNOWN 및 redirect 목적지 0, 미로그인 AUTH_REQUIRED, 확인되지 않은 0건 UNKNOWN. 실제 플랫폼 호출 0.
- AWS DB 작업 요청 집계(12/28~29 KST 해당 기록, 합계): 뮬 W02 16; 힙합플레이야 W02 13, W03 8; 힙합LE W02 14. 이전 실패 작업의 실제 생성은 12/29 23:03~04 KST, 직전 W02 15시대. 작업 한 건은 외부 HTTP 여러 건을 생성할 수 있으므로 이 수치는 HTTP 요청량 또는 rate-limit 원인 증명 아님. 당시 실제 HTTP 기록은 새 상세 모니터링 설치 전이어서 불완전.
