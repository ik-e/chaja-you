# 강사님 FinalProject 원본 전체 보존

> 기준: 2026-11-18 R01이 **강사로부터 GitHub 보존을 구두로 허락받았다고 확인**. 이는 사용자 제공 허락 사실의 기록이며, 모든 제3자에게 자유로운 재배포를 허가하는 라이선스 표시는 아닙니다.

## 보존 범위와 원칙

- 출처: [교육기관 Gitea `Lecture/FinalProject`](https://gt.isitsoft.kr/publicproj/aio-01d4-stu/src/branch/main/Lecture/FinalProject)
- 범위: 해당 **전체 폴더와 하위 파일**, 문서·샘플·가이드·지원 자료 및 해당 폴더에 포함된 기존 파일 전부
- 시점: GitHub Action이 Gitea `main`을 읽은 **그 시점**의 원본 commit SHA를 manifest에 기록
- 출력: `snapshots/<원본 커밋 40자리>/Lecture/FinalProject/`에 모든 파일을 **원본 바이트 그대로** 저장
- 변경 통제: 과거 스냅샷을 덮어쓰지 않고 새 커밋이 생기면 **새 디렉터리** 생성. 파일 변환·요약본은 이 폴더 밖에서 관리
- 무결성: 파일별 SHA-256, 크기, 원본 경로/commit, 총 파일수/총 바이트를 자동 생성·검증
- 공개 범위: 현재 `ik-e/chaja-you`는 public GitHub 저장소. 내부 팀 보존에 대한 구두 허락으로 기록하고, 원본의 재사용/재배포는 강사의 안내 범위에서만

## 실행

`python tools/archive_full_finalproject.py --archive` 는 네트워크를 통해 Gitea **지정 공개 저장소**의 해당 폴더만 다운로드하여 원본 스냅샷을 작성합니다. `--verify` 는 이미 저장된 스냅샷의 누락·초과·변형·해시 오류를 검출합니다.

GitHub Action [archive-full-instructor-finalproject.yml](../../../.github/workflows/archive-full-instructor-finalproject.yml)은 전용 작업 브랜치에서 실행하며 **기존 TASK/WBS/Phase/프로젝션 산출물/대시보드를 수정하지 않습니다.**

**보존과 채택을 구분합니다.** 원본 자료의 목차/가이드가 새로 배포되더라도 기존 기획·기술 선택이 자동 변경되는 것은 아닙니다.

## 스냅샷 내 파일

실제 업로드된 각 버전의 `manifest.json`에서 파일 목록과 링크를 확인합니다. 가이드 개정 시 `snapshot commit`을 갱신하지 않고 새 스냅샷을 만듭니다.


## 2026-11-24 동기화

- 최신 원본: [`299a7016748aab57c2de9f03fd38a8b09df4c07e`](https://gt.isitsoft.kr/publicproj/aio-01d4-stu/src/commit/299a7016748aab57c2de9f03fd38a8b09df4c07e/Lecture/FinalProject)
- [최신 자료 목차](snapshots/299a7016748aab57c2de9f03fd38a8b09df4c07e/Lecture/FinalProject/Doc/README.md) · [무결성 manifest](snapshots/299a7016748aab57c2de9f03fd38a8b09df4c07e/manifest.json)
- 이전 원본 `f074d8f2698728102a40fba6d0bacb7b4e702ea3` 대비 22개에서 39개 파일로 증가. 신규 17개(가이드 8종의 HTML/PDF와 목차 1개), 경로 이동 6개(기존 문서 3종의 HTML/PDF), 내용 변경 0개, 실제 삭제 0개(SHA-256 비교).
- 신규: Step2 설계-동작 연결, API 서버·백그라운드 워커; Step3 모델·도구·서비스 평가, 단일 에이전트 상태전이 그래프, 자기성찰 테스트 결과서; Step5 CI/CD; CodingAgent A2UI, AI 에이전트 금지사항.
- [원본 수집 및 검증 실행](https://github.com/ik-e/chaja-you/actions/runs/45350802771) 성공. R01 요청에 따라 PR 없이 main에 원본과 보존 안내만 반영. 기존 기획·설계·TASK·WBS 및 기술 선택은 변경하지 않음.

## 2026-12-02 동기화

- 최신 원본: [`f6567fab4052a1b013c0b9c87a260f2010d447bf`](https://gt.isitsoft.kr/publicproj/aio-01d4-stu/src/commit/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject)
- [전체 원본 스냅샷](snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/) · [무결성 manifest](snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/manifest.json)
- 원본 수집 시점: 2026-12-02 14:43:24 KST. 전체 45개 파일, 19,750,585 bytes(별도 manifest 제외).
- 직전 원본 `299a7016748aab57c2de9f03fd38a8b09df4c07e` 대비 39개에서 45개로 증가. 신규 8개, 내용 수정 4개, 원본 경로 삭제 2개, 동일 SHA-256 기반 경로 이동 0개, 변경 없는 파일 33개.
- 신규(Step4, 각 HTML/PDF): AI 보안 가드레일 설계문서 작성 가이드, AutoHealing 구현결과서 작성 가이드, 협업 아키텍처 설계서 PPT 작성 가이드, 중간발표 시연준비문서 가이드.
- 수정(Step3, 각 HTML/PDF): 단일에이전트 상태전이그래프 설계서 가이드, 자기성찰 테스트결과서 가이드.
- 원본에서 삭제(Step4, HTML/PDF): 멀티에이전트 AutoHealing 적용가이드. 이전 스냅샷은 그대로 유지한다.
- [원본 수집 및 SHA-256 검증 실행](https://github.com/ik-e/chaja-you/actions/runs/46819165052) 성공. 검증된 수집 브랜치의 스냅샷 Git tree를 그대로 main에 추가한다. R01 요청에 따른 원본 보존만 수행하며, 기존 기획·설계·TASK·WBS와 기술 선택을 변경하지 않는다.

## 2026-12-17 동기화

- 최신 원본: [`5f45ac51257f2111c3293ebcc66c2eca934d05f5`](https://gt.isitsoft.kr/publicproj/aio-01d4-stu/src/commit/5f45ac51257f2111c3293ebcc66c2eca934d05f5/Lecture/FinalProject)
- [전체 원본 스냅샷](snapshots/5f45ac51257f2111c3293ebcc66c2eca934d05f5/Lecture/FinalProject/) · [무결성 manifest](snapshots/5f45ac51257f2111c3293ebcc66c2eca934d05f5/manifest.json)
- 원본 수집 시점: 2026-12-17 15:47:56 KST. 전체 56개 파일, 21,060,898 bytes(별도 manifest 제외).
- 직전 2026-12-02 스냅샷 `f6567fab4052a1b013c0b9c87a260f2010d447bf` 대비 신규 11개, 수정 1개, 원본 경로 삭제 0개, 변경 없는 파일 44개.
- 신규 자료: JBB 및 LogHub 준비 자료와 결과 데이터/샘플, System-One 의사결정 가이드, Step5 자동화 AI 애플리케이션 작성 가이드.
- 새 스냅샷의 56개 파일·크기·SHA-256은 원본 커밋의 Git blob과 모두 일치한다. 기존 세 스냅샷도 저장소 Git blob 기준으로 manifest와 모두 일치한다. Windows 작업 사본은 CRLF 줄바꿈으로 변환될 수 있으므로 검증기는 체크아웃 파일 대신 저장소 blob을 확인한다.
- 원본 보존만 수행하며 기존 기획·설계·TASK·WBS와 기술 선택은 변경하지 않는다.


## 2026-12-28 동기화

- 최신 원본: [`940a285075af7695cdb4cdffb02c45c77c851571`](https://gt.isitsoft.kr/publicproj/aio-01d4-stu/src/commit/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject)
- [전체 원본 스냅샷](snapshots/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/) · [무결성 manifest](snapshots/940a285075af7695cdb4cdffb02c45c77c851571/manifest.json)
- 원본 수집 시점: 2026-12-28 15:04:41 KST. 전체 60개 파일, 22,582,659 bytes(별도 manifest 제외).
- 직전 2026-12-17 스냅샷 `5f45ac51257f2111c3293ebcc66c2eca934d05f5` 대비 신규 4개, 수정 1개, 원본 경로 삭제 0개, 변경 없는 파일 55개.
- 신규 Step5 원문: [통합 테스트 결과서 작성 가이드 HTML](snapshots/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc/Step5/STEP5_통합테스트결과서_작성가이드.html) / [PDF](snapshots/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc/Step5/STEP5_통합테스트결과서_작성가이드.pdf), [배포 아키텍처 설계도 작성 가이드 HTML](snapshots/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc/Step5/STEP5_배포아키텍처설계도_작성가이드.html) / [PDF](snapshots/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc/Step5/STEP5_배포아키텍처설계도_작성가이드.pdf).
- 수정: [Doc/README.md](snapshots/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc/README.md)에 위 두 가이드 링크 및 설명이 추가되었다.
- 기존 도구로 원본 Git blob 전체를 보존하고 파일별 크기 및 SHA-256 무결성을 검증했다. 원본 채택 여부와 팀 산출물은 별도 검토 대상으로 유지한다.
