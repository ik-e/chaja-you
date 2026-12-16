# V29 발표자 검토 의견 반영

- 기준 V28 747e06507117a642e90152c2a247f4f8682fa597. 본문 14장, Q&A 목차 1장, 상세 29장 = 44장. 기존 순서/전개 58/18분20초 유지.
- 9장: 녹색 수치 문장 삭제. 수치/시험 조건은 노트와 Q&A에 보존.
- 10장: 3개 구간 ‘등록 대상 확정’. ‘로그인 생략 / 인증 상태 재사용’으로 축약. 실제 인증·권한 검사는 유지. 사용자 흐름 Q05/Q18 용어 동기화. 내부 저장본·계약 불변.
- 11장: R02~R05 화면 라벨을 팀원으로 변경. 품질 사례는 문제와 구체 개선/재시험을 1:1 대응. 승인 정보 부족→주소·자료 표시/변경 차단(KM-T05/PG adapter 25건); 새 레슨 재로그인 필요→유효 인증 재사용(B 로그인 POST 0, 접수 1); 자동화 화면 미표시→실행 관찰 연결(A 70/66, B 67 프레임). TASK-070에서도 확인. 기존 제목·오류 안내 등 모든 독립 반례의 완전한 해결은 주장하지 않고 Q21 유지.
- 근거: [초기 독립 검증](https://github.com/ik-e/chaja-you/blob/ecb12aab97457c9affab8d6c7e26d992649e5af3/docs/artifacts/runs/RUN-TASK-069-AUTH-MOCK-20261209.json) · [독립 재검증](https://github.com/ik-e/chaja-you/blob/96648a206384a618f559e0467a8783cbe553be32/docs/artifacts/runs/RUN-TASK-069-AUTH-MOCK-RECHECK-20261209.json) · [개선 PR #98](https://github.com/ik-e/chaja-you/pull/98) · [승인 정보 보완](https://github.com/ik-e/chaja-you/blob/14b9715adb5448967f8c6385a2c87f0648d16809/product/lesson-registration/evidence/R01-F02-DEMO-READINESS-20261209.json).
- 정적 검사: {"total":44,"main":14,"mainSteps":58,"mainSeconds":1100,"flowPreserved":true,"changedSlides":[9,10,11,20,33,36],"greenRemoved":true,"registrationLabels":3,"loginShort":true,"teamLabels":8,"qualityRows":3,"qaAnswers":45,"onlyExpected":true}
- 실제 Chromium 렌더링/키 조작/현장 리허설은 별도 검증 필요. V28까지의 미검증 사항 유지.
