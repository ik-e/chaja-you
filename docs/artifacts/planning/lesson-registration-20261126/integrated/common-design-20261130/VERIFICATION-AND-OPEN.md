# 검증 및 미결정

이번 조회에서 이전에 읽지 못했던 대용량 DEF/ACT 전체 JSON을 Git blob 경로로 확보했다. 원본 파일을 수정하지 않고 모든 계약 및 정의/후보 인덱스를 생성했다.

| 원본 확인 | 수량 |
| --- | --- |
| actions | 1123 |
| definitions | 155 |
| atomic_values | 404 |
| fields | 70 |
| relations | 19 |
| slots | 2185 |
| axes | 60 |
| old_new_actions | 58 |
| user_candidates | 330 |
| works | 36 |

| 인덱스/변경 | 수량 |
| --- | --- |
| actions | 1123 |
| unique_legacy | 1123 |
| definitions | 155 |
| user_candidates | 330 |
| old_new_actions | 58 |
| delta_terms | 15 |
| delta_actions | 24 |
| flows | 7 |
| interfaces | 8 |
| decisions | 10 |
| invariants | 16 |
| old_platform | 44 |
| delete | 7 |
| monitor | 14 |

| 역할 | 동작 1차 | 동작 교차 검토 | 정의 1차 |
| --- | --- | --- | --- |
| R02 | 0 | 765 | 51 |
| R03 | 566 | 557 | 60 |
| R04 | 557 | 0 | 0 |
| R05 | 0 | 296 | 44 |

R05 동작 1차 0은 기존 동작 1123의 주체가 인간/내부 시스템뿐이라는 기존 원장 특성에 따른 것. 외부 동작/공식 근거 추가 책임과 교차 검토를 수행한다. 라우팅은 제안이며 실제 합의 아님.
| 이전 플래그(중복 가능) | 수 |
| --- | --- |
| SPLIT_ACTION_CANDIDATE_NOT_REBOUND | 9 |
| TARGET_VS_CONTEXT_ROLE_UNCONFIRMED | 55 |
| LEGACY_WRITE_REQUIRES_TRANSITION_OR_VALUE_REBIND | 12 |
| TARGET_MISSING | 5 |
| OFFICIAL_EXTERNAL_EVIDENCE_REQUIRED | 98 |
| EXCLUDED_FROM_BASE | 27 |
| DIRECT_PROJECTION_WRITE_REVIEW | 6 |
| EXTERNAL_COMPOUND_BLOCKED | 3 |
| SOURCE_BINDING_PENDING | 320 |
| ABSENCE_OPERAND_CHANGE_REQUIRED | 70 |

구조 검사: unknown_work_refs, duplicate_delta_ids, action_collisions, term_collisions, unknown_member_sources, unblocked_platform_rows 모두 0. 개별 의미 검증 완료 0, runtime 시험 0, 실제 외부 실행 0, 팀 ACK 0. 기존 18 규칙 PARTIAL/BLOCKED 유지. 628개 플래그 없는 계약 역시 의미 승인으로 간주하지 않는다. 기존 1123과 신규 계약의 의미적 재바인딩, 원자 대상·상태·입출력·오류·도달성 전수 검증은 남는다. 대표 흐름은 미실행. 실제 플랫폼 지원/권한을 입증하지 않는다.

## 미결정 원장
| ID | 항목 | 협의 책임 | 필요 결정/근거 | 현재 적용 |
| --- | --- | --- | --- | --- |
| Q01 | 버전 보존 fallback | R02/R03→R01 | 전체 vs 최신+이전5 비용/복잡성/권리/참조 근거 | 전체 보존 기본 |
| Q02 | 임시저장·동시 편집·no-op | R02/R03/R04 | 주기/미완성 허용/복귀/폐기/충돌, 명령과 확정 저장 계약 | I04,I08 유지 |
| Q03 | 버전 열람 UX | R04/R02→R01 | 목록/특정본 조회 범위; 복원/다운로드 별도 | 보존 설계 진행; UI 후보 |
| Q04 | 삭제 지원/효과 | R05/R02/R03 | 7 플랫폼 공식 경로/대상/공유 영향/독립 증거; 비공개와 차이 | mock-only |
| Q05 | 기존 수정/갱신 hold | R05/R02 | 지원·필드 제한/예외 증거 | 기존 hold 유지 |
| Q06 | P2 인증 유지·신청 조회 | R05/R03/R02→R01 | 공식 허용/동의/철회/최소 권한/격리/폐기·개인정보 필드/보존 | 비활성; 1차 비차단 |
| Q07 | 자체 인증 공급자/외부 계정 cardinality | R03/R02/R05→R01 | 공식 인증 방식 및 동일 외부 계정 연결 정책 | owner 필수, 공급자/물리 미정 |
| Q08 | 오류/Auto-healing | R03/R05/R04 | 스토리 후 구체 오류/효과/복구/시험 | I08~I14 유지 |
| Q09 | 기존 구현 영향 | R03/R04/R05/R02→R01 | H1~H9/I3/I4/Store/PREP/Viewer 및 신규 논리 매핑, 호환/이관 | 코드 변경 별도 TASK |
| Q10 | 개별 용어 전수 검증 | 전원→R01 | 18 검증 규칙의 각 ID 의미·대상·전이·입출력/근거/도달 검토 | 충돌 구간만 HOLD; 전체 PASS 아님 |

main·기존 코드·팀원 작업 브랜치·TASK 변경 없음. 팀 ACK·정식 TASK 분배·실제 외부 실행 별도 승인.
