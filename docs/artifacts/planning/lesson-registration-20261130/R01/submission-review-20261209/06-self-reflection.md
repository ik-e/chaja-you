# 찾아you · 자기 성찰 로직 테스트 결과서 — 부분 근거

> DLV-06 · 2026-12-08 기준 / 12-09 제출 준비 · **팀장 검토용 개정 후보. 승인·공식 제출·배포 아님.**
> 설계 방향 1db8af53 / 구현 후보 153db7c1 / 기존 제출 기준 RB-03. 서로 다른 기준의 검증 결과를 합산하지 않는다.

**제출 판단: 실제 모델 동일 입력 A/B의 원실행 증거 미확인. 12/4 마감 지연. 합성 기능 검증과 실제 모델 품질 비교는 별개다.** 신규 실험 결과를 생성하거나 비용/정확도/개선률을 추정하지 않는다. 재설계에서는 후보 보정과 외부 실행 오류 대응을 별도 처리하고, 사용자 보완은 새 독립 요청으로 한다. 최종 시험 및 결과는 해당 담당자의 원실행 근거와 실제 승인된 실행 조건 확보 후 추가한다.

## 1. 시험 대상과 평가 규칙

PREP 후보 생성 → 결정적 기준별 평가 → 근거가 있는 후보 오류만 제한 보정 → 같은 기준으로 재평가 → 정상·질문·안전 종료. 특히 회당/월/패키지 가격 단위가 충돌할 때 근거 없이 환산·추정하지 않는다. 일반 실패 재시도와 Auto-Healing·외부 재제출은 자기 성찰과 다르다.

A: 자기 성찰 보정 비활성(결정적 검사 및 안전 차단 유지). B: 보정 활성. 동일 input fixture, model/version, prompt/config, 결정적 평가 규칙 및 최초 생성 조건 고정. 초기 모델 비교 실험은 이 A/B가 아니다.

합격 조건(시험 전 계획): 근거 없는 값·승인 0, 잘못된 후보 ready 반환 0, 보정 가능한 오류의 기준별 실제 개선 확인, 근거 부족 질문/안전 종료, 정상 후보에 불필요한 보정 없음, 모든 실행의 상한·종료 이유 기록. 구체 모델·반복 횟수·timeout·평가 분모는 담당 검토 후 실행 전에 고정한다.

## 2. 시험 데이터와 기준

| TC | 분류 | 입력/후보 조건 | 기대 결과 |
| --- | --- | --- | --- |
| SC-01 | 정상 | 충분한 원본·근거·유효 후보 | 정상 유지, 불필요 보정 없음 |
| SC-02 | 보정 가능 | 원본 값·인용은 일치하나 지원하지 않는 필드 매핑 | 값·인용을 보존한 허용 필드 재매핑·재평가 |
| SC-03 | 보정 불가 | 가격 단위 충돌·VAT/회당 시간 불명 | 질문·차단, 추정 금지 |
| SC-04 | 혼합 | 미등록 필드 또는 근거 없는 사실 | 거절; 근거 확인되는 부분만 보정 |
| SC-05 | 실패 | 모델 불가·보정 실패 또는 상한 | 안전 종료, 성공 표시 금지 |
| SC-06 | 경계 | revision 변경·timeout | stale 적용 차단; 재시도/보정 구별 |

탐색용과 최종 비교용 fixture를 구분할 계획. 정확 fixture SHA·정답·기준별 평가 함수/버전을 실행 전 고정한다. 위는 기존 6개 시나리오의 개정 계획이지 실제 데이터 건수/합격률 아님.

### 재사용 가능한 기존 합성 시험과 새 평가의 경계

기존 main에는 선택적 1회 필드 재매핑 보정 wrapper가 있으며 실제 모델 호출 없이 FakeExtractor/Corrector를 주입한 단위시험 6개 메서드가 존재한다. [실험 구현](https://github.com/ik-e/chaja-you/blob/d386c584956d92fc3f28709753a1e50b7efc83af/product/lesson-registration/src/lesson_registration/preparation/reflection.py) · [test_reflection.py](https://github.com/ik-e/chaja-you/blob/d386c584956d92fc3f28709753a1e50b7efc83af/product/lesson-registration/tests/modules/preparation/test_reflection.py) · [기존 모델 비교 및 개발 기록](https://github.com/ik-e/chaja-you/blob/d386c584956d92fc3f28709753a1e50b7efc83af/product/lesson-registration/tests/modules/preparation/PLAN.md).

동일 main 제품 코드의 12/3 [CI 기록](https://github.com/ik-e/chaja-you/actions/runs/47014119000/job/143939171622)에서 PREP 독립 시험 61개와 bootstrap replay 통과를 확인했다. 아래는 기존 테스트 코드의 검증 조건과 그 suite 통과를 연결한 **합성 기능 검증 근거**이며, 개별 모델 실행 로그·정량 정확도/비용 또는 RB-03 통합 수용 결과가 아니다.

| 기존 테스트 메서드 | 합성 조건 | 검증 assertion |
| --- | --- | --- |
| test_single_format_correction_preserves_other_grounded_candidates | 정상 제목 + 미지원 가격 필드 | 보정 호출 1회, 정상 제목 보존, 가격 사실 후보, ready=false |
| test_synthetic_ab_corrects_field_without_promoting_missing_vat | 동일 원본 180000원, 미지원 필드 | A unsupported issue; B 정확 필드 사실 후보, 양쪽 ready=false, VAT 포함 패키지 값 확정 없음 |
| test_correction_cannot_change_or_drop_quote_or_value | 후보 삭제 또는 180000원 값을 210000원으로 변조 | 원본 후보 보호, blocking unsupported, ready=false, 패키지 확정 없음 |
| test_source_price_conflict_is_preserved_without_correction | 180000원 또는 210000원 | 보정 호출 0, conflict blocking |
| test_ungrounded_value_is_not_a_correction_opportunity | 210000원 후보, 근거 180000원 | 보정 호출 0, ready=false, 패키지 확정 없음 |
| test_corrector_timeout_maps_to_safe_model_unavailable | 보정기 timeout | PortFailure MODEL_UNAVAILABLE, 내부 세부 문자열 비노출 |

기존 합성 A/B는 SC-02·SC-03·SC-04·SC-05 관련 안전 설계의 부분 근거로 활용한다. 신규 시험의 SC ID와 1:1 동일 입력/정답/평가라는 가정은 금지한다. 기존 모델 비교 실험은 보정 A/B가 아니며, 신규 실제 모델 A/B에 기존 초기 모델 비교 비용이나 토큰 수를 재사용하지 않는다.

## 3. 단계별 실행 기록

| TC | 초기 | 기준별 평가/근거 | 보정 | 최종 평가 | 판정 |
| --- | --- | --- | --- | --- | --- |
| SC-01 | 미실행 | 미실행 | 미실행 | 미실행 | NOT_RUN |
| SC-02 | 미실행 | 미실행 | 미실행 | 미실행 | NOT_RUN |
| SC-03 | 미실행 | 미실행 | 미실행 | 미실행 | NOT_RUN |
| SC-04 | 미실행 | 미실행 | 미실행 | 미실행 | NOT_RUN |
| SC-05 | 미실행 | 미실행 | 미실행 | 미실행 | NOT_RUN |
| SC-06 | 미실행 | 미실행 | 미실행 | 미실행 | NOT_RUN |

## 4. 동일 입력 A/B 비교

| TC | A | B | 개선 |
| --- | --- | --- | --- |
| SC-01 | NOT_RUN | NOT_RUN | 미측정 |
| SC-02 | NOT_RUN | NOT_RUN | 미측정 |
| SC-03 | NOT_RUN | NOT_RUN | 미측정 |
| SC-04 | NOT_RUN | NOT_RUN | 미측정 |
| SC-05 | NOT_RUN | NOT_RUN | 미측정 |
| SC-06 | NOT_RUN | NOT_RUN | 미측정 |

동일 번호·동일 입력의 실제 결과를 연결한다. 실패/중단을 분모에서 제외해 성과를 부풀리지 않는다. 정상·보정 가능·보정 불가 입력 모두 유지.

## 5. 증빙 로그

각 run: TC/run ID, fixture SHA, code SHA, model/prompt/config, 기준별 결과/issue code와 원본 근거 ID, 수정 요약, 보정 횟수, 최종 판정, 종료 이유, token/time/cost, 재현 명령과 결과 링크. 내부 추론 원문·자격증명·개인정보 금지. R02의 실제 기존 증거를 우선 확인하고 승인 환경에서 실행. 새 유료 모델 호출 승인 없음.

## 6. 종료 사유 및 개선 집계

정상 통과 / 보정 후 통과 / 질문·상한·실패 안전 종료를 나누고 기대와 관측을 대조한다. 이 개정의 신규 A/B 증빙 0건 확인(실행 여부 미확인). 개선률·정확도·오류 탐지·종료율 산출 불가. 0건 미확인을 0%/100% 결과로 표현하지 않는다.

## 7. 토큰·시간·비용

동일 A/B의 실제 token/time/cost 및 보정 추가비용을 기록해 정확성·사용자 직접 부담 개선과 비교. 전 항목 미측정. 사용량·비용 추정은 실측 결과로 쓰지 않는다.

## 8. 종합 판정 및 후속

현재 제출 후보의 신규 실제 모델 A/B는 NOT_RUN / 실행 증거 미확인. 기존 합성 보정 기능은 독립 회귀 suite에서 검증된 부분 근거가 있다. 실제 결과가 확보될 때만 위 표를 채운다. 12/4 마감 전 시험 권한·실행 조건·버전·fixture·평가를 확정하고 동일 A/B의 실제 결과, 안전한 종료, 비용 및 실패를 기록한다. 결과 부족 시 미실행/미확인을 숨기지 않는다.


## 9. 12/8 변경 영향 및 미확인

기존 합성 6개 시험 메서드의 근거 및 12/3 CI 기록은 이전 snapshot 범위에 한함. 12/8 구현 독립 검증의 MOCK 접수 결과는 자기 성찰 실제 모델 A/B 결과가 아니다. 새 END 참조, typed 보완, 근거 보존, 시간 제한/늦은 출력 폐기, 사용자 응답 후 새 작업 여부를 후속 검증 대상으로 추가한다. 제출 전 실제 시험 여부 및 증빙 원본을 담당자와 확인한다. A/B의 모델·입력·프롬프트·평가 기준·실행 환경이 동일하지 않은 결과를 비교값으로 합산하지 않는다.

## 기준 및 증거
- [통합 설계와 적용 경계](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md) · [정책 v04](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/effective-policy-v04.json) · [구현 순서](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/implementation-order-v01.json)
- [독립 구현 검증](https://github.com/ik-e/chaja-you/blob/57fc468aeeca2384f1357a79a3887d4f6fff22c8/docs/artifacts/evaluations/independent/IV-IMPLEMENTATION-20261207-CODEX-20261208-09DC8D6.json) (대상 09dc8d65), [보완 후보/미실행 기록](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/R01-INTEGRATION-FIX-20261208-01.json) (153db7c1)
