# 17개 API 최소 계약 검토 후보
근거: AUTH blob 8bcd3cc695ff6ee069403b5dedb1da9ffdf101cb, LESSON cd2f8521eca5c04d136a50e7c732e8a6c5ba02af, PLATFORM a0d2114f82dcf53767a3ee2958583bc48e62b20c, EXTERNAL-WORK-MINIMAL e0ad4abf1218f5b7e3d0a8b0da9767c6d2e8b1d8. 기존 정본 변경 전 후보.
## 최소 계약 목록
A01 POST /auth/google 기존 GIS form/cookie 및 303 유지.
A02 GET /account 계정 조회 명칭 유지, 현재 data:null.
A03 DELETE /account body 없음, data:null. 계정 탈퇴 명칭.
A04 DELETE /auth/session body 없음, data:null.
L01 POST /lessons {snapshot_type:draft|latest,content,materials} -> 201 {lesson_id}, Location. 전체 레슨 반환 제거 후보.
L02 GET /lessons -> [{lesson_id,title,snapshots:[draft|latest|applied],observations:[Observation]}]. 존재 여부 3 boolean 대신 배열 후보. 알림에 필요한 연결 대상의 최근 심사/연락 관측 요약만 반환.
L03 GET /lessons/{lesson_id} -> {lesson_id,snapshots:{draft,latest,applied},materials,observations:[Observation]}. 기존 저장본 계약 유지. 최근 관측 정보 상세 제공. 내부 record_id 제외.
L04 PUT /lessons/{lesson_id}/draft {content,materials} -> data:null.
L05 PUT /lessons/{lesson_id}/latest {content,materials} -> data:null.
L06 DELETE /lessons/{lesson_id} -> data:null.
L07 DELETE /lessons/{lesson_id}/draft -> data:null.
P01 GET /platforms -> [{platform_id,name,operations:{CREATE:availability,READ:availability,UPDATE:availability,DELETE:availability,IMPORT:availability}}]. availability supported|unsupported|unverified. IMPORT는 READ만으로 지원 확정 금지, 역변환/연결 검증 필요.
W01 POST /preparations {operation,targets:[{lesson_id,platform_id}]} -> {preparation_id?,targets:[{lesson_id,platform_id,executable,inputs?,missing?,error?,effects?}]}.
W02 POST /external-targets/observe {targets:[{platform_id,lesson_id?}]} -> 202 {work_id}. lesson_id 생략 시 플랫폼 소유 등록물 목록.
W03 POST /executions {preparation_id,targets:[{lesson_id,platform_id}]} -> 202 {work_id}.
W04 GET /works/{work_id} -> {status,interaction?,results?}. 종료 결과는 operation을 결과 종류 구분에 필요한 경우 반환; 조회/변경/불러오기 결과 정확 스키마 후속.
I01 POST /imports {work_id,targets:[{platform_id,url,lesson_id:UUID|null}]} -> 202 {work_id}. 기존 조회 근거에 한정. 신규 draft/applied 후보, 기존 저장본 보존.
## 관측 기록 재사용
Observation={platform_id,url,observed_at,review?,student_requests?}; 상세 L03에는 registration_status/exposure_status도 필요 시 포함. 각 정보는 확인된 값과 absent/not_applicable/unsupported/unknown 구분을 보존. 최신 시도 실패를 최신 성공으로 위장 금지: 마지막 확인 시각과 최근 실패를 구분해 표현할 상세 계약 필요. 정확 현재 applied 연결 및 소유 계정 범위로 operations 참조; 연결 해제/삭제 후 과거 알림 제외. 이전 확인 기록과 비교 가능한 경우에만 변경 표시; 최초 관측 신규 사건 단정 금지. 별도 알림 API/테이블 없음. L02 목록에서 알림 표시 가능한 후보이며 과거 전체 이력 및 미연결 등록물 알림은 범위 아님. 목록 부하 실측 필요.
## 남은 검증
L01/L04/L05 축소 응답은 서버 정규화/자료 병합 결과를 UI가 즉시 필요로 하는지 확인 후 확정. 공통 미연결 materials 전체 교체는 다른 저장본 영향 때문에 보류; 명시 범위 계약 필요. 공통 envelope 유지 후보, code/message 중복은 실제 소비 확인 후 판단. W04 배치 로그인 대상 식별, 조회 범위별 오류, 결과 종류, 불러오기 record_id, 배치 END, 실제 7개 플랫폼 매핑, DB V11 고정 플랫폼 ID 충돌 검증 필요. 기존 보안/승인/불명 처리 유지. 정적 검토만, 실행 테스트 없음.
