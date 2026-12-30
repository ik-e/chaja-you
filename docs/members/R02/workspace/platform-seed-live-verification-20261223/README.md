# R02 플랫폼 참고 데이터 후보

기준은 R01의 `21f1079f`입니다. 실제 로그인된 화면을 읽기 전용으로 확인했습니다. 플랫폼에서 저장·제출·삭제를 실행하지 않았습니다.

| 파일 | 용도 | 확인 수준 |
|---|---|---|
| `prompie.candidate.json` | 기존 프람피 참고 데이터와 같은 형식. 레슨 분야 카테고리 선택자 1건 수정 | `select.service-select` 0건, `select#category_2` 1건 직접 확인. 다른 동작은 미검증 |
| `soomgo.candidate.json` | 기준 숨고 참고 데이터의 비교용 사본 | 확인된 변경 없음. 전체 항목을 검증했다는 뜻이 아님 |
| `taling.candidate.json` | 기존 참고 데이터와 같은 구조의 최소 탈잉 후보 | 클래스 목록·상세 탭의 읽기 요소만 기입. 쓰기 동작 없음 |

검증 결과와 미확인 항목의 정본은 `docs/artifacts/research/R02_PLATFORM_SEED_LIVE_REVIEW_20261223.json`, 탈잉 관찰 정본은 `docs/artifacts/candidates/R02_TALING_PLATFORM_SEED_CANDIDATE_20261223.json`입니다. 위 세 JSON은 구현·시드 정본에 바로 복사할 완성본이 아닙니다.
