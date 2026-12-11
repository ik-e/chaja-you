# 7개 플랫폼 통합 레퍼런스 — R01 검토 초안

- 상태: 통합 검토 초안. 조사 완료·실서비스 허용·DB 채택 아님.
- 기준: [관측 기록 잠정 형식](https://github.com/ik-e/chaja-you/blob/8622242cc1655fec531b3f41126ea9419b91599e/docs/artifacts/research/PLATFORM-OBSERVATION-WORKING-FORMAT.md) 및 [상위 완료 기준](https://github.com/ik-e/chaja-you/blob/8622242cc1655fec531b3f41126ea9419b91599e/docs/human/responses/HRESP-20261210-02_platform-evidence-standard.md).
- 입력: [R03 통합 초안](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [R04 12/11 추가 조사](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_입력절차_재점검_종합보고서_v0.2.md), [R05 관측](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json), [R05 네트워크](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json), [R05 가림 영상 색인](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/README.md).
- 원본을 이동·복제하지 않고 고정 revision에 연결했다. 관찰 보고와 실제 원본 구분. 개인정보·인증 데이터의 신규 수집/복제 및 외부 실행 없음.

| 플랫폼 | 검토 파일 | 업무 | 화면/영역 | 필드 정의 항목 | 우선 공백 |
|---|---|---:|---:|---:|---|
| 크몽 | [JSON](kmong.json) | 4 | 11 | 56 | 신규 생성부터 접수/공개까지 요청 결과별 전체 경로 |
| 탈잉 | [JSON](taling.json) | 4 | 16 | 26 | 심사/공개, 그룹·일정 폼 |
| 숨고 | [JSON](soomgo.json) | 4 | 10 | 18 | 제공 서비스 추가 저장 및 일반 서비스 제거 |
| 프람피 | [JSON](prompie.json) | 4 | 15 | 38 | 신규 분야/커리큘럼/가격 행 등록 및 삭제 |
| 뮬 | [JSON](mule.json) | 4 | 6 | 13 | 게시 후 수정·정확한 목록/상세 URL 패턴 추가 확인 |
| 힙합플레이야 | [JSON](hiphopplaya.json) | 4 | 6 | 15 | 기존 글 수정 및 재조회 |
| 힙합LE | [JSON](hiphople.json) | 4 | 5 | 9 | 기존 글 수정 및 재조회 |
| 합계 | 7개 | 28 | 69 | 175 | — |

필드 정의 항목 수는 반복 구조·선택지·선행 폼을 포함한 JSON 항목 수이며 물리 입력칸 수나 완료율이 아니다. 일부 화면 그룹은 정확한 URL/하위 폼 재확인 필요.

## 검토 방법
- 각 JSON의 관측자료는 원본 위치와 보고 기록을 구별한다. 업무 흐름은 관측한 대상과 조건을 유지하며 서로 다른 세션을 단일 성공 경로로 합치지 않는다.
- 팀원 원본으로 각 업무 경로, 화면별 전체 필드/조건, 결과 확인 및 원본 연결을 재검증한다. 동일 원본 재판독은 독립 실행으로 세지 않는다. 미확인·조건 차이·실제 불일치 구별.
- R04 자체검증 v0.2의 12/9/7 판정은 R04 자료 기준이며, 통합 전체 완료율로 사용하지 않는다.
- R03: 업무/흐름 및 관측 대상 대조. R04: 실제 수행 영상/저장·결과 대조. R05: 화면 조건/네트워크 및 원본 대조. 수정 제안은 검토본 기준으로 전달하고 같은 파일 동시 수정하지 않는다. 이 분담은 R01 권장 검토 방향이며 팀원 수신/완료 확인 아님.
- 기존 원본으로 해결할 수 없는 공백만 추가 조사. 실제 외부 쓰기·결제 등은 별도 승인 범위 유지.

## 작성 단계 검사
- JSON 직렬화 대상 7개, 등록·수정·삭제·조회 각 4개(28개), 화면/업무 자료 참조 키, 필드 기본 구조, R05 영상 색인 항목 46개 검사 통과.
- R04 최신 보고와 R03/R05 기존 기록의 비교는 통합 작성 단계 검토이며 독립적인 영상 전수 재판독·원시 요청 비교 및 팀 합의는 아직 아니다.
- 원본 접근/보존·정확한 URL·필드별 제약·미관측 업무의 공백은 플랫폼 파일 내부에 유지한다.
