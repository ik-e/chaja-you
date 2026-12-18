# TASK-072 프람피 FAQ 기존 ID·신규 네트워크 관측 대조 (2026-12-18)

상태: 근거 연결 초안 / REVIEW_ONLY. 구현·운영 Reference 갱신·v0.7 변경 없음.

## 기준 자료
- R03 2026-12-14 EVIDENCE-INDEX (commit a4cc4869cf2394118793d6cacd88a0bc50b38e61), 섹션 `#prompie-p20`.
- R03 PAGE-OBSERVATION-CHECKLIST 동일 commit, PROMPIE-P20 행.
- R01 platform-reference-20261212/prompie.json (commit a57b14c66e69e1a2b14b3f710325565f82da3a81), FAQ 항목.
- main Reference V06.3 `prompie.candidate.json`, FAQ page_url와 items: [].
- 2026-12-18 사용자 제공 Chrome DevTools Network Headers/Payload/Response 캡처 및 저장 완료 팝업 대화. 인증 값은 산출물에 기록하지 않음. 캡처는 대화 첨부 자료이며 GitHub 영구 근거 경로 미배정.

## 기존 ID 대조
| 구분 | 기존 ID / 키 | 신규 관측 | 판정 |
|---|---|---|---|
| 페이지 | **PROMPIE-P20** | `https://prompie.com/partners/profile/me/faq/` | URL 일치, 기존 페이지 ID 연결 가능 |
| 필드 | 기존 고유 필드 ID 미확인 | API body `faq_id`, `faq_answer_text` | 신규 전송 키 근거. `faq_id`는 화면 입력칸으로 단정 금지 |
| 동작 | 기존 고유 동작 ID 미확인 | FAQ 저장 POST | 기존 저장 버튼 관측과 의미 연결, ID 생성 보류 |
| 전이 | 기존 고유 전이 ID 미확인 | 동일 페이지 저장 → 200/성공 응답 → 완료 팝업 | URL 이동 여부·DOM 상태 별도 확인 필요 |
| 결과 | 기존 고유 결과 ID 미확인 | 200 OK, JSON `{\"messages\":\"성공\"}`, `저장 되었습니다.` | 정상 경로 관측; 새로고침 후 동일 답변 유지: 사용자 후속 관측으로 확인. 변경 전후 차이 및 POST와의 인과관계 미검증 |

## 관측된 요청·응답
- 요청: `POST https://prompie.com/api/partners/profile/me/faq/`
- Payload: Form Data, `faq_id=10`, `faq_answer_text` (실제 답변 문구는 개인정보/콘텐츠 최소화 차원에서 여기 재기재하지 않음).
- 응답: HTTP 200, JSON `{\"messages\":\"성공\"}`.
- UI: `저장 되었습니다.` 팝업.
- Request Content-Type의 정확한 값, 실패 응답, 삭제 API, 영구 저장, 실제 DOM locator 미확인.

## 기존 조사와 차이
- R03 EVIDENCE-INDEX의 PROMPIE-P20은 기존 FAQ 입력/저장 버튼 화면을 확인했으나 실제 요청·응답 원문은 X, STEP03 전이는 △로 기재.
- R01 프람피 통합 초안은 FAQ 문항별 답변(15~1,000자)과 문항별 API 저장을 보고했으나 wire 키는 미확인으로 기재. 길이 제약은 이번 네트워크 관측으로 재검증되지 않음.
- 이번 캡처는 해당 정상 저장 사례의 API 키·메서드·응답 근거를 보완함. 과거 보고의 모든 조건을 확정하거나 플랫폼 규격 변경을 입증하지 않음.

## 다음 검증 / HOLD
1. REF-STEP 상세 원본에서 필드·동작·전이·결과 고유 ID가 별도 존재하는지 확인. 미확인 상태에서 임의 ID 생성 금지.
2. 실제 DOM의 답변 입력 locator와 저장 버튼 locator 확인.
3. 사용자가 새로고침 후 동일 답변 유지를 확인함(2026-12-18). 다만 동일 값 재저장 사례이므로 변경값 반영 인과관계는 HOLD. 별도 값 변경 전후 비교가 필요.
4. 요청 Content-Type과 실패·빈값·길이 제한은 별도 허용된 관측에서 검증.
5. 운영 Reference 적용, 자동 변경 확정, 외부 CRUD 실행은 범위 밖.

## 2026-12-18 후속 대조
- 사용자 후속 관측: FAQ 저장 이후 새로고침하여 답변이 남아 있음을 확인.
- 저장 후 재조회 관측: PASS(동일 값 표시). 변경된 값의 반영 인과관계: HOLD.
- R03 STEP06-RECHECK의 PROMPIE-P20 항목은 기존 요청/응답 원문 공백 및 같은 값 재저장 한계를 명시. 이번 정상 API 관측은 요청·응답 공백을 일부 보완하나 변경값 인과관계는 여전히 미확인.
- 기존 자료에서 고유 ID로 확인한 것은 PROMPIE-P20뿐. 필드·동작·전이·결과 별도 고유 ID는 조회한 R03 STEP06 자료 및 R01 프람피 JSON에서 발견되지 않음. '없음'으로 확정하지 않고 추가 원본 조회 대상으로 유지.

## 4종 ID 추가 원본 대조 (2026-12-18)
- 기존 `page-crud/template.json` (commit 4c7dea26): 페이지에는 `id`가 있지만 하위 `입력.필드[]`와 `전이[]`의 행동·도착·결과에는 별도 고유 ID 필드가 없다. 즉 이 형식 자체는 하위 4종의 고유 ID 부여를 요구하지 않는다.
- R01 `platform-reference-20261212/prompie.json` (commit a57b14c): FAQ의 문항별 답변·문항별 API 저장 보고는 있으나 하위 4종 고유 ID는 명시되지 않는다.
- V06.3 `prompie.candidate.json` (main): FAQ `page_url`에 `items: []`만 존재하므로 해당 후보에는 필드/동작 ID 및 전이/결과 정의가 없다.
- R03 STEP06 EVIDENCE-INDEX / RECHECK (commit a4cc486): `PROMPIE-P20` 페이지 ID 및 요청·응답 공백은 확인되지만, FAQ 하위 필드·동작·전이·결과 고유 ID는 확인되지 않는다.
- 결론: 위 확인된 기존 정의들에 **재사용 가능한 FAQ 하위 4종 고유 ID가 기재되어 있지 않음**. 이는 저장소 전체에 존재하지 않는다는 증명이 아니다. `faq_id=10`은 플랫폼 API 문항 식별값이지 Reference 필드 ID가 아니다. 새 고유 ID를 임의 생성하지 않음.
- 권고: `PROMPIE-P20` 하위 의미 항목(문항별 답변, 저장하기, 성공 응답·팝업, 새로고침 후 유지)에 관측 근거를 연결하되, 개별 ID 도입은 팀 규격 결정 후 진행. 실제 변경값 반영은 HOLD.

## TASK-072 설계 처리 흐름과 프람피 FAQ 관측 대조 (2026-12-18)
> 범위: 기존 Reference 자료 및 위 네트워크 관측을 근거로 한 사례별 가능성 검증. v0.7 설계서 본문 전체의 조항별 대조를 완료했다는 뜻이 아님.

| 설계 처리 단계 | 사례에서 확보한 근거 | 판정 | 이유 |
|---|---|---|---|
| 관측 수집 | PROMPIE-P20, 저장 POST, 요청 키, 200/성공 JSON, 팝업, 새로고침 후 유지 | PASS(정상 사례) | 실제 요청·응답 근거 확보 |
| 기존 Reference 연결 | 기존 페이지 ID PROMPIE-P20 및 FAQ 문항별 답변·저장 의미 | PASS(페이지), PARTIAL(하위) | 기존 하위 ID 없이 의미 연결만 가능 |
| 변경 감지 | 과거 원본에 wire 키가 없고 이번 관측에는 존재 | HOLD | 과거 미관측은 플랫폼 변경의 증거가 아님. 이전·현재 동일 대상의 비교 가능한 두 관측 필요 |
| 수정 후보 생성 | API 키·정상 응답을 기존 FAQ 설명에 대한 추가 근거로 제시 가능 | REVIEW_ONLY | 변경 확정 후보가 아니라 관측 보강 후보. 운영 Reference 직접 수정 금지 |
| 후보 검증 | 정상 저장 성공과 새로고침 후 동일 값 유지 | PARTIAL | 값 변경 인과관계·DOM locator·실패 분기 미확인 |
| STALE·실패·롤백 | 이번 관측에는 실패나 버전 전환 사건 없음 | NOT_TESTED | 기존 정책을 실제 실행한 것으로 판단 금지 |
| R05 인계 | URL, 기존 페이지 ID, API 요청·응답, 미확인 사항 요약 가능 | FORMAT_REVIEW | 실제 인계 및 수신 검증은 수행하지 않음 |

결론: 정상 저장의 관측→기존 페이지 Reference 연결은 가능. **플랫폼 변경 감지 성공이나 Reference 자동 수정·채택은 입증되지 않음.** 기존 Reference에 없는 ID·스키마 추가 없음. 구현 보류, v0.7 및 운영 Reference 불변.
