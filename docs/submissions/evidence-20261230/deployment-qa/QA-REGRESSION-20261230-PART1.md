# 12/30 개발 배포 및 회귀 QA 1차 (11:04~11:13 KST)

## DevCell01 배포
- GitHub 개발 이미지 게시 52658148349와 배포 52659048003 성공. Candidate `e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f`. SSM 검증 `dddf03ec-564d-4357-9b11-70b9fa0acd43`: `/health`, `/ready`, `/release.json`, `/login`, `/` HTTP 200, API와 release pointer·frontend e0de 일치. 실제 API/worker/egress-proxy healthy, API image `sha256:f4845299d8b49b2dd3e2562bfa85ba7061055c30eceb3b3025119949a3f059b7`, worker image `sha256:d882402cb08ad0b6caae6964d37cf6eca3ecffbd1bd662de71a0ecf218ac779b`. Worker 시작 02:01:51Z, API 02:02:07Z. DevCell01 paired auth-renewal true 실제 worker env 검증, 내부 단일 RPC 망/strict proxy 유지. 실제 기능 성공을 설정만으로 주장하지 않음.
- Prometheus 실제 target `prometheus`, `backend`, `node-resources` 3/3 up, firing alert 0, Grafana health200/db ok, HTTP trace drop 및 observation error 0(시점 snapshot). SSM 0f5d26c1-6c84-4956-85fd-d292e90fb6d6. 실제 크몽 viewer login POST allowed 관측; 이전 구간의 외부 요청 합계와 혼용하지 않음.

## 회귀 1차
| ID | 실제 조작 및 결과 | 판정 |
|---|---|---|
| DEP-01/02 | 배포 버전 및 이미지 일치, 5경로 HTTP200, healthy; monitoring 3/3, firing0, Grafana200 | PASS (health/metrics snapshot; 확장·장애복구 미검증) |
| QA-18 | 6개 플랫폼 목록의 뮬 상태가 `조회 지원 미확인`으로 표시됨. AWS 뮬 조회 요청하지 않음 | PASS (표시), live READ NOT_RUN |
| QA-15 | Chrome 자체 로그인 보관 켜짐 확인. 기존 08:41 목록 11건. 새 W02 요청 1824, work/goal 1826/1827; 로그인 필요 시 기존 값 유지, 자동 팝업 없음, 사용자가 로그인 열기 클릭을 위임, iframe 화면 수신 및 직접 로그인. END 1828 및 1829 SUCCESS, 11:06 새 목록 11건, 외부 등록물 수정 없음. SSM f193ab15-fbc4-4590-9d98-1be88fffaf15/db0b79dd-c04f-4735-98d5-0665810732f8 | PASS (신규 목록 및 인증 대기/직접 로그인) |
| AUTH-01 | 사용자 11:06 로그인 완료. 쿠키 값/명칭 비공개 expiration metadata 12:06:35~36 KST 2개, 장수명 8개 (SSM 1454a1d6-f116-4ad5-ada3-0dce6afc3aaa). 만료 후 단 1회 12:07:10 재조회 예정. | PENDING (자연 갱신 미검증) |
| QA-01 | 신규 시험 레슨 `차자유 QA1230 전 기능 회귀 테스트` UUID `84c75d80-560a-416d-a76b-e54e6368e391`. 65,000원 입력 후 금액 기준 누락으로 save blocked, 1회 선택 후 input format valid, 임시저장 성공, 목록 4→5, 임시저장 3→4. | PASS (형식 오류 및 draft create) |
| QA-02 | 새로고침 시 작성 중인 레슨 있음+이어서 작성 표시, 클릭 후 제목·요약·상세·주제·65,000원·50분 복원. 최신본 저장 버튼 클릭 성공, 버전 2, draft/latest 둘 다 synthetic title/상품/amount/minutes 동일, applied NULL. 독립 PostgreSQL TLS read-only SSM 113c42bb-b813-42ae-8e13-426b3b7714ca, cddc9104-1365-4fae-9dd0-1b85fa06fdbc. 기존 4건의 내부 레슨을 변경하지 않음. | PASS (복원+정상 latest save) |
| QA-22 | 별도 Edge 미인증 환경에서 정확 시험 레슨 보호 URL 접근 → 로그인 화면, 최신 버전 약관 링크. | PASS (미인증 보호), 계정 분리/로그아웃 회귀 미실행 |
| QA-03/04 | Chrome native 파일 선택 모달을 원격 도구가 조작할 수 없어 fixture 업로드/재생 미완. Edge에서 같은 계정 인증 후 재개 예정. | BLOCKED (시험 도구/인증, 제품 파일 기능 결함으로 판정하지 않음) |

기존 등록물·계정·외부 플랫폼 쓰기 없음. 나머지 QA-05~14/16~17/20/23~31 기능은 신규 결과 나오면 각 사례별 추가. 내부 시험 레슨 정리 전 자료 검증 필요. 이 문서는 1차 경과보고이며 전체 QA 통과를 의미하지 않는다.
