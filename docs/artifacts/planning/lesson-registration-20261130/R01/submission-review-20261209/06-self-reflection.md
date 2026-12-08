# 찾아you · 자기 성찰 로직 테스트 결과서

**레슨 정보 후보의 필드 오류 탐지·제한 보정·재검증**

2026-12-08 · 팀장 검토용

> 결과 요약: 기존 합성 시험에서 근거가 있는 미지원 필드의 재매핑, 원문 보존, 잘못된 보정 거부와 실패 처리를 확인했다. 실제 모델이 보정하는 성능은 시험하지 않았다. 보정 로직은 실험용이며 현재 제품 실행 경로에 연결되지 않았다.

## 1. 목적·범위 및 로직

레슨 정보를 플랫폼 입력 항목으로 변환할 때 생성된 후보의 필드 분류가 잘못될 수 있다. 원문 값과 인용은 정확하지만 필드만 지원되지 않는 경우에 제한적으로 재분류하고, 보정 결과가 기존 검증 조건을 충족하는지 확인한다.

자기 성찰은 교육 과정의 공식 문서 명칭이다. 본 시험에서는 생성·오류 탐지·보정·재검증을 별도 책임으로 구분한다. 동일 모델의 자기 평가가 독립 평가보다 우수하다고 전제하지 않는다. 실제 모델 기반 보정, 모델 간 성능 비교, 브라우저 실행 오류 개선, 장애 복구는 이 결과서의 검증 범위에 포함하지 않는다.

```mermaid
flowchart TD
 A["초기 후보 생성"] --> B{"형식 및 원문 값·인용 확인"}
 B -->|부적합| E["초기 후보 유지"]
 B -->|적합| C{"미지원 필드 존재?"}
 C -->|없음| E
 C -->|있음| D["해당 후보의 필드 보정 요청: 최대 1회"]
 D --> F{"허용 필드 및 값·인용 다중집합 동일?"}
 F -->|아니오| E
 F -->|예| G["유효 후보와 보정 후보 결합"]
 E --> V["준비 결과 검증"]
 G --> V
 V --> R["준비 결과 또는 미충족 사유 반환"]
 D -->|보정기 오류| X["안전 오류 종료"]
```

실제 구현은 `BoundedReflectionExtractor`와 `PreparationProvider`이다. 보정기는 인터페이스로 주입되며 기존 시험에서는 고정 응답을 반환하는 대역을 사용한다. 보정 가능한 후보가 없거나 초기 후보의 형식·근거에 문제가 있으면 보정기를 호출하지 않는다. 원문 정보의 충돌 및 필수 정보 부족은 최종 준비 검증으로 판단한다. 보정 후 값과 인용의 동일성을 검사해도 올바른 의미적 재분류를 보장하는 것은 아니므로 실제 모델의 의미 정확성은 별도 검증 대상이다.

관련: [단일 에이전트 상태 전이 설계서 검토본](https://github.com/ik-e/chaja-you/blob/f2a4d66cb8b924009cff9fda057a52271eeac87f/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/05-single-agent.md) · [보정 구현](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/src/lesson_registration/preparation/reflection.py) · [준비 검증 구현](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/src/lesson_registration/preparation/provider.py).

## 2. 환경·조건·합격 기준

| 항목 | 조건 |
| --- | --- |
| 실행 기준 | 2026-12-03 GitHub Actions, checkout `8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3` |
| 시험 도구 | Python unittest, FakeExtractor, Corrector |
| 데이터 | 모의 크몽 프로필과 합성 레슨 문장 |
| A: 보정 미적용 | 초기 후보 → PreparationProvider |
| B: 보정 적용 | 동일 초기 후보 → 제한 보정 wrapper → 동일 PreparationProvider |
| 보정 상한 | 최대 1회; 호출 자체의 재시도 없음 |
| 실제 LLM | 생성기·보정기 모두 모의 응답. 실제 모델 및 유료 API 미사용 |

A/B 비교는 SC-02에 한해 기존 코드에 직접 존재한다. SC-01·03~06은 개별 기능·안전성 시험이며 A/B 쌍으로 계산하지 않는다.

시험 코드에 이미 작성된 assertion을 다음 평가 기준으로 정리한다. 기준 번호와 시험 번호는 이번 보고서의 추적용 식별자이며, 당시 별도 사전등록 문서가 존재했다고 주장하지 않는다.

| 기준 | 합격 조건 |
| --- | --- |
| E01 오류 탐지·보정 | 근거가 있는 미지원 필드를 탐지하고 허용 필드 후보로 재매핑 |
| E02 원문 보존 | 유효 후보 유지, 보정 후보의 값·인용 변경 및 삭제 금지 |
| E03 미충족 조건 유지 | 원본 충돌·근거 불일치·VAT 불명 등을 임의로 확정하지 않음 |
| E04 호출 제한 | 보정 요청 최대 1회; 시험된 충돌·근거 불일치 사례는 보정 호출 0회 |
| E05 안전 종료 | 보정기 timeout을 MODEL_UNAVAILABLE로 전달하고 내부 예외 내용 미노출 |

## 3. 시나리오별 비교

| TC | 초기 후보·문제 | 보정 동작 | 기대 및 확인 결과 |
| --- | --- | --- | --- |
| SC-01 | 정상 제목과 미지원 가격 필드 | 가격 필드만 재매핑 1회 | 제목 보존, 가격 사실 후보 확인, 준비 미완료 |
| SC-02 | 미지원 가격 필드, VAT 정보 없음 | 보정 끔/켬 비교 | 켬: 가격 사실 후보 확인. 양쪽 모두 준비 미완료 |
| SC-03 | 미지원 가격 필드 | 후보 삭제 또는 금액 변조 시도 | 보정 거부, blocking unsupported 유지 |
| SC-04 | 동일 가격 필드에 서로 다른 두 값 | 보정 호출 없음 | blocking conflict 유지 |
| SC-05 | 값과 원문 인용 불일치 | 보정 호출 없음 | 준비 미완료, 패키지 확정 금지 |
| SC-06 | 미지원 가격 필드 | 보정기 timeout 주입 | MODEL_UNAVAILABLE, 내부 오류 상세 미노출 |

### SC-02 동일 입력 A/B

원본: “첫 패키지 180000원”

| 비교 항목 | A. 보정 끔 | B. 보정 켬 |
| --- | --- | --- |
| 초기 생성 후보 | /unknown-price, 180000, 인용 180000원 | 동일 |
| 오류 탐지 | unsupported 이슈 확인 | 미지원 필드 확인 |
| 보정 응답 | 없음 | /packages/0/price로 재매핑 (고정 대역 응답) |
| 검증 결과 | unsupported 이슈 존재 | /packages/0/amount_vat_included_krw 사실 경로 존재 |
| 최종 등록 준비 여부 | ready=false | ready=false |
| 판단 | 미지원 필드 처리 필요 | 필드 보정 가능성 확인; 패키지 최종값 미확정 |

내부 사실 후보 경로는 VAT 포함 가격 확정과 다르다. A에서 해당 사실 경로의 부재 또는 B에서 unsupported 이슈가 제거됐는지를 직접 검증한 assertion은 없으므로, 필드 정확도 개선율 및 오류 제거율을 수치화하지 않는다.

## 4. 추적 증빙

| 증거 | 확인 내용 |
| --- | --- |
| [시험 코드](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/tests/modules/preparation/test_reflection.py) | ReflectionTests의 6개 테스트 메서드 및 assertion |
| [보정 로직](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/src/lesson_registration/preparation/reflection.py) | 미지원 필드 검사, 보정 1회 호출, 보정 결과 제약 검사 |
| [준비 검증](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/src/lesson_registration/preparation/provider.py) | 최종 필드·사실·필수 조건 검증 및 실패 처리 |
| [WORKSPACE.json](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/WORKSPACE.json) · [dev.py](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/dev.py) | r02-preparation 시험 경로 및 unittest discovery |
| [CI 실행 로그](https://github.com/ik-e/chaja-you/actions/runs/47014119000/job/143939171622) | run 47014119000 / job 143939171622 / PREP 61 tests, OK, 1.954s |

CI는 전체 준비 모듈 시험 결과를 집계한다. 해당 checkout의 시험 코드와 discovery 경로를 대조해 6개 메서드의 통과 근거를 확인했다. **개별 테스트 실행 로그와 시간 순서 trace는 미확보**이며, 아래 사례별 결과는 코드의 assertion 및 전체 CI 통과에 기반한 재구성이다. 별도의 새 실행이나 원시 trace를 생성한 것으로 표현하지 않는다.

## 5. 종료·비용·성능

| 항목 | 결과 |
| --- | --- |
| 직접 관련 시험 | 6개 메서드 통과 (전체 CI 집계 및 코드 대조 근거) |
| 동일 입력 A/B | 1쌍 (SC-02) |
| 전체 등록 준비 합격 | A 0/1, B 0/1 (의도된 준비 차단) |
| 확인한 보정 효과 | 가격 필드 재매핑 후 사실 후보 확인. 최종 준비 성공률 개선은 없음 |
| 보정 상한 | 코드상 1회. SC-01·03은 1회, SC-04·05는 0회 호출 assertion 확인 |
| 안전 종료 | SC-03~06: 보정 거부·충돌·근거 불일치·예외 처리 |
| 실제 AI 호출·토큰·비용 | 0회(합성 시험). 실제 모델 보정 추가 비용 미측정 |
| 시간 | PREP 전체 61개 1.954초; 개별 A/B 시간 및 추가 지연 미측정 |

합성 시험에서 기대대로 차단된 사례는 시험 PASS이지만 레슨 등록 준비 성공은 아니다. SC-03의 후보 삭제/변조는 두 subTest를 포함하나 하나의 테스트 메서드로 센다. 전체 61개를 보정 기능 시험 건수로 사용하지 않는다. 실제 모델 기반 보정의 평균 호출 수, 정확도 개선율, 비용 대비 효과는 산출할 수 없다.

## 6. 테스트 실행 기록

| TC | 입력 | 검증 assertion | 판정 |
| --- | --- | --- | --- |
| SC-01 | 제목은 합성 기타 레슨입니다. 첫 패키지 180000원 | 호출 1회 및 진단 일치, 제목 보존, 가격 사실 경로 존재, ready=false | PASS (CI 집계·코드 근거) |
| SC-02 | 첫 패키지 180000원 | A unsupported, B 사실 경로 존재, 양쪽 ready=false, B packages 없음 | PASS (CI 집계·코드 근거) |
| SC-03 | 첫 패키지 180000원 | 각 subTest에서 호출 1회, blocking unsupported, ready=false, packages 없음 | PASS (CI 집계·코드 근거) |
| SC-04 | 180000원 또는 210000원 | 보정 호출 없음, blocking conflict | PASS (CI 집계·코드 근거) |
| SC-05 | 180000원 | 보정 호출 없음, ready=false, packages 없음 | PASS (CI 집계·코드 근거) |
| SC-06 | 180000원 | MODEL_UNAVAILABLE, 예외 상세 문자열 미노출 | PASS (CI 집계·코드 근거) |

시험 번호와 실제 메서드:

- SC-01: `test_single_format_correction_preserves_other_grounded_candidates`
- SC-02: `test_synthetic_ab_corrects_field_without_promoting_missing_vat`
- SC-03: `test_correction_cannot_change_or_drop_quote_or_value`
- SC-04: `test_source_price_conflict_is_preserved_without_correction`
- SC-05: `test_ungrounded_value_is_not_a_correction_opportunity`
- SC-06: `test_corrector_timeout_maps_to_safe_model_unavailable`

정상 후보의 보존은 SC-01에서 검증되지만, **정상 후보만 존재하는 입력의 무보정 통과**는 이 시험 세트에서 독립적으로 확인되지 않았다. 보정 거부·timeout은 확인되었으나 실제 제품의 사용자 이관 및 실제 모델 호출의 시간 제한 시험은 별도 필요하다.

## 7. 실행 추적 샘플

**SC-02: 필드 재매핑** — 시험 코드와 assertion으로 확인할 수 있는 논리적 처리 순서. 실제 개별 실행 trace는 아니다.

| 순서 | 단계 | 확인 내용 |
| --- | --- | --- |
| 1 | 후보 생성 | FakeExtractor가 /unknown-price=180000, 인용 180000원을 반환 |
| 2 | 오류 탐지 | 미지원 필드 식별; 원문·값·인용 일치 조건 |
| 3 | 제한 보정 | Corrector 대역이 /packages/0/price로 재매핑한 후보 반환 |
| 4 | 보정 결과 검사 | 허용 필드 및 값·인용 동일성 확인 |
| 5 | 준비 검증 | 가격 사실 경로 확인, 패키지 최종값 미확정 |
| 6 | 종료 | ready=false; 부족한 정보 확인 전 등록 준비 완료로 표시하지 않음 |

**SC-06: 보정기 실패** — 미지원 가격 필드 → Corrector의 TimeoutError → PreparationProvider의 MODEL_UNAVAILABLE. 내부 예외 문구 비노출을 assertion으로 검증했다. 실제 API timeout 실행이 아니라 예외 주입 시험이다.

근거: [시험 코드](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/tests/modules/preparation/test_reflection.py) · [구현](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/src/lesson_registration/preparation/reflection.py) · [CI 원로그](https://github.com/ik-e/chaja-you/actions/runs/47014119000/job/143939171622).

## 8. 결과 요약

이번 시험에서 확인한 것은 **필드 분류 오류를 제한적으로 보정하고, 보정 과정에서 원문 사실의 변경과 근거 없는 확정을 방지하는 소프트웨어 로직**이다. 합성 입력에 대해 기능 및 일부 안전 조건을 확인했으나, 실제 AI가 적절한 보정 후보를 생성하는지는 확인하지 않았다.

- 유지할 사항: 결정적 규칙 검증, 원본 대조, 근거 부족 또는 충돌 시 사용자 확인.
- 검토할 사항: 동일 모델 또는 독립 모델에 의한 의미적 평가·보정은 실제 품질 및 비용 검증 후 선택. 보정 루프를 필수 제품 기능으로 전제하지 않는다.
- 추가 시험: 고정 입력과 독립 채점 기준으로 실제 모델 보정 미적용/적용 비교, 정상 단독·보정 가능·보정 불가·실패 사례별 출력 및 종료 근거, 호출 횟수·토큰·시간 수집.

재현 명령(기존 코드, 합성 시험):
```sh
git checkout 8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3
cd product/lesson-registration
uv sync --locked --all-groups --python 3.12
uv run --locked --all-groups --python 3.12 python dev.py test r02-preparation
```

개별 보정 시험만 재실행:
```sh
PYTHONPATH=.:src uv run --locked --all-groups --python 3.12 python -m unittest discover -s tests/modules/preparation -p test_reflection.py -v
```

강사 가이드 대응: 8개 항목 구성, 동일 입력 합성 A/B 1쌍, 시험 코드·CI 증거, 종료 및 비용 측정 범위를 기록했다. 실제 모델 비교, 순수 정상 무보정 시험, 개별 실행 trace 및 보정 비용·성능 측정은 미충족 또는 미확인으로 남긴다. 기존 합성 시험의 부분 결과를 실제 AI 보정 효과의 증명으로 사용하지 않는다.

[작성 가이드 보존본](https://github.com/ik-e/chaja-you/blob/0e3439b453241360a8516194bb6888f1f00f8054/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step3/%EC%9E%90%EA%B8%B0%EC%84%B1%EC%B0%B0_%ED%85%8C%EC%8A%A4%ED%8A%B8%EA%B2%B0%EA%B3%BC%EC%84%9C_%EA%B0%80%EC%9D%B4%EB%93%9C.html)

검토 상태: 기존 근거에 기반한 결과서. 신규 시험·유료 호출·제품 코드 변경·공식 제출은 수행하지 않았다.
