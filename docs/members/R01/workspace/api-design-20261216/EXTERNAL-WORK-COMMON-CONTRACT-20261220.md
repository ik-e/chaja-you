# 외부 업무 공통 계약 — 2차 보완
W02/W03/W04 공통 규범. 기존 계약의 충돌 문구보다 우선하며 개별 문서 동기화 필요.
1. W02/W03 POST는 durable REQUEST 수락 후 202 {code,message,data:{work_ref}} Location /works/{work_ref}. W02 읽기 승인 불필요, 필터로 확정한 applied 대상 집합 고정. 빈 집합도 종료 기록 생성. W04 GET은 기록 조회만. W02 응답 유실 시 명시 새 읽기 허용, 자동 반복 금지, 기존 업무는 유한 deadline 내 종료. W03 동일 준비 참조는 소유 확인 후 기존 수락 참조 반환(만료 이후에도 기존 수락 조회 가능); 신규 수락은 ready/유효기간/기준 검증. 준비 참조 단위 DB transaction lock 및 기존 REQUEST 확인, 원자 수락, 별도 멱등키 없음. 실제 DB 동시성 검증 후 확정.
2. 인증 필요 시 실행 전 동일 격리 브라우저에서 직접 로그인 대기, W04 interaction_required 및 owner-bound 단기 연결. GET은 재개하지 않음. 통신 계층 로그인 완료 신호는 힌트만, 실제 계정/권한 재관측 후 진행. 불충족/만료는 해당 대상 미도달 종료; W02 다른 대상 계속 가능. 실질 승인 변경은 새 준비/승인. 로그인 비밀 추출/복사/별도 저장 금지.
3. 상태 투영: 유효 END 우선 ended, 유효 대기 기록과 만료 전 연결 interaction_required, 시작 TASK와 유효 실행 소유권 running, 수락만 accepted. 만료/worker 유실은 내부 복구 담당자가 증거에 따라 END 기록; GET은 상태 변경 금지, 복구 전 상태 불일치 503. 상태 컬럼 추가 없음.
4. W03 결과 조합: external_effect confirmed + applied_update confirmed/not_required = SUCCESS; confirmed + failed = FAILED(외부 성공 명시); confirmed + unknown = UNKNOWN; failed/not_reached + not_required = FAILED; unknown + not_required = UNKNOWN. 기타 조합 금지. not_reached는 효과 발생 동작 미도달 입증, failed는 효과 불발 입증, unknown은 효과 불명. 실패/불명은 기존 applied 유지. 외부 효과 확인 후 DB 실패는 재쓰기 금지, 증거 기반 내부 DB 복구만. END와 applied 반영은 가능한 동일 DB transaction; commit 불명은 재조회, 기록 장애 지속 시 503 및 운영자 알림. 근거 없이 성공/실패 단정 금지.
5. W02 집계: 빈 대상 confirmed; 모든 대상 confirmed/not_found이면 confirmed(부재 자체는 관측 완료); 전부 blocked/unknown/auth_required이면 해당 상태; 그 외 혼합 또는 partial 포함은 partial. confirmed는 요청 범위 관측 완료 또는 근거 있는 unsupported/not_applicable/absent; unknown 필드가 있으면 partial 또는 unknown. not_found는 정확 대상 부재 입증, 기본 필드는 not_applicable. 대상별 결과와 누락 사유 보존. 인증 대기 종료 후 auth_required는 미해결 사유로만 반환.
6. 수강생 요청은 정확 연결 대상 귀속 및 최소 관리 정보만. 원문 메시지/연락처 기본 수집 금지, 필요성 입증 전 저장 금지. 실제 플랫폼 지원/귀속/보존기간 미검증; 미지원 또는 불명 구분.
7. 자원: 업무 종료/대기 만료/탈퇴 시 연결 차단 및 브라우저 반환, 로그아웃은 사용자 개입 대기 종료, 이미 승인되어 진행 중인 업무는 기존 정책대로 안전 완료 가능. 정리 실패 별도 TASK/END 및 운영자 알림, 안전 정리 재시도만. 종료 기록과 정리 결과 구분.
8. 동시성: 동일 외부 계정/플랫폼/정확 대상의 변경 업무 직렬화, CREATE는 동일 레슨/플랫폼 범위 후보; 실행 직전 최신 승인 기준 및 연결 재검증, 충돌은 미도달 종료. 계정 탈퇴/레슨 삭제와 실행 시작 공통 관문. 외부 I/O 중 DB transaction 유지 금지. 실제 lock/worker ownership 및 대상 식별 구현 검증 후속.
9. W05 없음. W02 현재 관측으로 과거 END 변경 금지. W04 결과는 kind별 구조, 진행 중 result 금지. 기존 US24/25/26 범위 및 실제 7개 지원 검증 후속.

## 통합 보완 규칙
- work_ref는 REQUEST id. 수락 RESPONSE 첫 참조는 REQUEST, 대표 업무 TASK 첫 참조도 REQUEST. 대표 TASK는 업무당 하나로 writer가 보장하며 하위 실행/정리 TASK와 구분. 대표 END 첫 참조는 대표 TASK, 동일 계정/버전. W04는 대표 END만 전체 종료로 투영. END data는 outcome/result/errors만, 실패/불명 errors 필수. 수락과 대표 TASK 생성 원자성은 구현 검증 대상.
- END는 불변. 외부 효과 확인 후 DB 복구가 필요하면 별도 복구 TASK/END로 원 업무 참조 및 근거 기록. 가능한 내부 복구는 대표 END 확정 전에 수행한다. END 확정 후 복구는 별도 operations 기록으로만 관리하며 W04 원 종료 결과는 유지한다. recovery 응답 필드 추가 없음. 현재 저장 상태는 L03 또는 L02로 확인하며 과거 업무 결과를 변경하지 않는다. 자동 외부 재쓰기 금지.
- applied 배열에서 정확한 연결 삭제 시 같은 트랜잭션에서 삭제 항목의 자료 포인터 제거, 후속 인덱스 포인터 재배치, 나머지 snapshot/자료 보존 및 참조 유효성 검증. 실패 시 전체 DB 변경 롤백. 실제 DDL 실행 검증 후속.

- 마지막 applied 연결 삭제로 draft/latest/applied가 모두 없어지는 경우 해당 레슨 ID를 동일 DB 트랜잭션에서 논리 삭제한다. 외부 삭제 효과 확인 후에만 적용하며 다른 외부 대상에 대한 삭제를 유발하지 않는다. L06 자체는 내부 논리 삭제만 수행한다. 실행 전 사용자에게 레슨 논리 삭제 영향 고지 및 승인 기준 결합, 실행 직전 재검증; 영향 변경 시 새 준비/승인. 실제 DDL 및 동시성 검증 후속.
