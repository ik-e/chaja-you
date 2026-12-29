# 강사 가이드 대조 및 추가 오류 주입 증빙
기준 revision: 5f45ac51257f2111c3293ebcc66c2eca934d05f5. 모든 가이드 요건을 완료했다고 주장하지 않는다.

## A. STEP3 모델·도구·서비스 평가
이번 시험은 W03 자체 합성 12문항, 실제 모델+통합 fixture 2개, paired 반복 3개다. **BFCL 원본 30 + 팀 자체 30은 이번 시험에서 NOT_RUN**. 현재 브랜치 docs/submissions/2026-11-17_BFCL_예상_30문항.md는 과거 Android 연구 서비스의 평가 전 초안(공식 원본 아님, 미실행)이라 현재 점수로 사용할 수 없다.
후속 권장: BFCL 공식 원본 고정 revision·30문항·공식 채점기, 현재 W03 도구 계약으로 독립 팀 자체 30문항을 평가 전 작성. 첫 툴 선택, 다단계 안전 종료, 서비스 성공은 별도 점수로 보고. 별도 예산/모델/반복 승인 후 실행.

## B. 자기 성찰 결과서 8개 항목 대조
| 절 | 현재 증빙 | 판정/남은 사항 |
|---|---|---|
| 1 목적/검증 범위 | W03 관측→독립 검증→후보 또는 안전 종료 | 전용 초기 답안 비평 에이전트 아님 |
| 2 환경·조건·합격 기준 | manifest, 12개 사례, 3-turn/2-tool 상한 및 외부 추가 1회 정책 | W03 범위 충족 |
| 3 시나리오별 비교 | 최초 tool→preflight_rejected→hold/needs_user | 도구 피드백만, 자기성찰 초기·최종 채점 없음 |
| 4 동일 입력 A/B | 복구 OFF/ON, 동일 consent/HTML/데이터 | 복구 효과 비교이지 답안 보정 점수 비교 아님 |
| 5 추적 증빙 | invocation_id, tool_call_id, 근거, 실제 모델 IO, 해시 | W03 추적 충족 |
| 6 종료/개선 집계 | 정상 6/6, 불확실 3/3 안전 종료, 차단 3/3 무호출 | 자기성찰 합격률 개선율 NOT_RUN |
| 7 비용·시간 | 생성 토큰, count, provider & total latency | W03 충족; 자기성찰 보정 비용 미측정 |
| 8 종합/후속 | 실제 복구 vs 안전 종료 분리 | 필요성 결정 후 별도 자기성찰 A/B 추가 |

기존 docs/step3/자기성찰_테스트결과서.md 및 submission-rb03는 과거 PREP/추출 합성 A/B 부분 근거, 신규 실제 모델 SC 6건 NOT_RUN을 기록. 철회된 A2 및 현재 W03에 재분류하지 않는다.

## C. Auto-Healing 결과서 7개 절 대조

### 1 유형별 복구 절차
- 화면 구조 변경: 독립 미발생 증명 시만 2번째 claim + AI 후보 검증, 추가 외부 시도 최대 1회. 미검증 종료.
- 저장 후 응답 유실: UNKNOWN, 외부 효과 재시도 금지.
- 내부 기록 실패: 외부 효과 확정 뒤 DB 기록 트랜잭션 재시도. 외부 업무 재실행과 구분. 반복 실패 시 END 미기록/503 및 incident.
- 고아 업무/worker 중단: 기존 소유권 확인, 업무 600초+효과 안정화 120초 후 UNKNOWN 봉합, 이전 실행 재개/재제출 없음.

### 2 장애 주입 조건
구조 변경/native 저장 응답 유실: 실제 Playwright HTML fixture와 실제 모델, 외부 접속 차단. 내부 기록 실패: 합성 메모리 DB commit_script 주입. 고아 업무: ProcessDied 예외를 claim 확정 후 주입, fake clock 660/720초. 실제 DB/OS 중단 아님. t1/t2/t3/t4는 측정한 것만 표기. 경보는 내부 incident 생성까지이며 SMTP/SNS 전달 미측정.

### 3 장애별 측정 결과
| 유형 | 주입 수 | 사전 기대 판정 통과 | local elapsed | 결과 |
|---|---:|---:|---:|---|
| 구조 변경 ON (기존/계측 반복) | 2 | 2 | 18.312 / 18.563초 | confirmed, 복구 성공 |
| 저장 응답 유실 (기존/계측 반복) | 2 | 2 | 17.422 / 17.656초 | unknown, 안전 종료 |
| 일시 내부 기록 실패 | 1 | 1 | 0.078초 | confirmed, 내부 기록 복구, 외부 재실행 0 |
| 지속 내부 기록 실패 | 1 | 1 | 0.047초 | 503, END 0, 내부 incident |
| 고아 claim 유예 전 (가상 660초) | 1 | 1 | 0.032초 | 503 pending, 탈취 안 함 |
| 고아 claim 유예 완료 (가상 720초) | 1 | 1 | 0.046초 | 200 UNKNOWN, incident / 재시도 금지 |

확정된 fixture 기준 8/8 사전 기대 동작 만족. 복구 성공은 구조 변경 2건+일시 내부 기록 1건 총 3/3의 하위 분모, 나머지는 안전 종료/대기. 8/8을 복구율로 표현 금지.

### 4 산식 및 로그
w03-paired-timings.json의 실제 t1/t3/t4 및 API 결과, w03-supplement-fault-injection.json의 DB/orphan 이벤트. 최초 직접 구동에서 pytest autouse DB clock이 누락되어 orphan after-grace가 503으로 실패(3/4); 최초 기록 보존(w03-supplement-first-run.json). 동일 source fixture DB clock을 추가하고 4/4 재측정. t3→t4=18.453−18.406=0.047초(native save→worker readback), 모델·bridge 소요는 앞구간. t2 경보 미측정으로 t2−t1 감지 시간 산출 불가. 지속 DB failure WORK_RECORD_UNCONFIRMED 내부 incident, 유예 완료 EXTERNAL_EFFECT_UNKNOWN 발생. 실제 알림 전송 시간 아님.

### 5 복구 정책
동의·scope 적격, 미발생 증명 없는 재시도 금지, 외부 시도 최대 2회(초기+1). 내부 DB 기록 재시도와 구분. 공급자 오류는 안전 중단: 폐기 local 키 401에서 generation 0, hold, 예약 유지. 운영 scope 미설정 상태는 우회하지 않음.

### 6 대표 시나리오
AH-W03-01 구조 변경→성공; AH-W03-02 저장 응답 유실→UNKNOWN; AH-DB-01 내부 기록 단발 실패→confirmed; AH-DB-02 지속 실패→503+incident; AH-ORPHAN-01 유예 전 보류; AH-ORPHAN-02 유예 후 UNKNOWN. 전부 격리 합성 직접 실행, 실제 외부 쓰기 0건.

### 7 결과 및 증빙
네 장애 가족의 격리 코드 실행 증빙. 실제 배포 인프라 장애 주입, 경보 포함 t1~t4, 실제 알림 수신·모니터링 동일 incident_id, 운영 반복 MTTR은 미검증. 가이드 부분 충족. 추가 회귀 21/21, 기존 177/177 합계 198/198; 추가 비용 0, 실제 성공 생성 31회 그대로. 제출에는 결과와 미검증 범위를 유지한다.
