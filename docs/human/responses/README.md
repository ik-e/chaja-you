# 사람 응답

검토 화면에서 판단이 필요한 항목이 생기면 [TEMPLATE](TEMPLATE.md)를 복사해 `HRESP-YYYYMMDD-NN_짧은제목.md`로 저장합니다.

사람 응답은 AI 원본을 직접 편집하는 대신 **의도·승인·수정 지시의 출처**가 됩니다. AI는 응답을 읽고 관련 ADR·state·spec·task를 갱신하며, 중요한 결정에는 이 응답 파일을 근거 경로로 연결합니다.

## 최근 작업 지시

- [HRESP-20261214-02 · 크몽 형식 기준 7개 플랫폼 레퍼런스 완성](HRESP-20261214-02_kmong-reference-format-and-seven-platform-completion.md)

- [HRESP-20261214-01 · 7개 플랫폼 레퍼런스 완성 및 검증](HRESP-20261214-01_platform-reference-completion.md)

## 최근 적용 응답

- [HRESP-20261211-02 · 기록 형식 자율성 및 관측 결과 구분](HRESP-20261211-02_platform-observation-format-flexibility.md)

- [HRESP-20261211-01 · 플랫폼 관측 자료·관측 사실 구조](HRESP-20261211-01_platform-observation-structure.md)

- [HRESP-20261210-02 · 플랫폼 원천 데이터 수집 및 완료 기준](HRESP-20261210-02_platform-evidence-standard.md)

- [HRESP-20261210-01 · 중간발표 및 7개 플랫폼 독립 조사](HRESP-20261210-01_midterm-and-independent-platform-research.md)
- [HRESP-20261209-01 · 시연 우선 범위 및 담당 작업 배정](HRESP-20261209-01_demo-readiness-priority-and-assignment.md)

## 기존 중복 ID 처리

[상태 원본](../../artifacts/state/current.json)의 `human_input.legacy_response_id_collisions`에 역사적 중복 3그룹(7개 원본 경로)을 명시한다. 원본을 재번호화하거나 이동하지 않는다. 모든 권위 근거는 전체 파일 경로로 식별하며, `project_docs.py --check`는 관측된 중복 그룹과 등록된 과거 예외의 정확한 일치 및 응답 출처 ID/경로의 일치를 검증한다. 새로운 중복은 허용하지 않는다.

## 최소 규칙

- 새 HRESP ID를 배정하기 전에 기존 응답 파일과 예약/작업 브랜치의 ID를 확인한다. 이전 중복 ID는 전체 원본 경로로 식별하며 원문을 대리 변경하지 않는다. ID만으로 모호한 과거 응답을 선택하지 않는다.
- `target`에는 `OPEN-01`, `TASK-005`, `ADR-002`처럼 검토 대상 ID를 적습니다.
- `action`은 `approve`, `modify`, `reject`, `defer`, `clarify` 중 하나를 사용합니다.
- 결정의 이유보다 중요한 새 제약이나 의도가 있으면 별도로 적습니다.
- AI는 적용 후에도 사람 응답 원문을 삭제하거나 의미를 바꾸지 않습니다.
- 응답이 서로 충돌하면 최신 파일을 자동 우선하지 말고 사람에게 충돌을 표시합니다.
