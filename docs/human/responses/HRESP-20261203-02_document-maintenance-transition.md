# HRESP-20261203-02 · 문서 정리 종료 및 유지 관리 전환

- target: STATE-001, TASK-058, WORK-CONTEXT, 문서 관리 규칙
- action: approve
- authority: R01
- date: 2026-12-03
- drafted_by: AI (R01 대화 지시 기록)

## 사람의 지시 원문

> 좋아 그러면 이대로 반영하고 팀원들에게 전달하면 될 것 같아

## 승인 대상 및 근거

앞선 판단은 현행·이전 자료의 분류, 작업별 필수/조건부/선택 입력, 의도·상태·TASK·계약 연결 및 각 owner 직접 보고 체계가 마련되었으므로 별도의 전수 문서 정리나 추가 물리적 분리를 종료하고 유지 관리로 전환하는 것이었다.

- [검증 기준 commit](https://github.com/ik-e/chaja-you/commit/c76399ca4a9bcec70e9f93cd2400d42dc066caa2)의 [문서 CI](https://github.com/ik-e/chaja-you/actions/runs/46996720198): 회귀 36개, 상대 참조 715개 및 고정 참조 41개 누락 0, 프로젝션 56개 확인.
- [공통 CI](https://github.com/ik-e/chaja-you/actions/runs/46996720146) 통과. 이전 간헐 실패의 원인 해결 및 전체 제품 수용은 별개.

## 적용 범위

신규 산출물 분류·채택 기준 변경 시 이전 기준 분리·의도/상태/참조 동기화는 해당 업무에서 수행한다. 실제 정보 혼입이나 참조 오류 발견 시에만 추가 정리한다. 기존 문서 전수 재분류·참조 보호 자료의 물리적 이동·별도 관리 구조 확대를 요구하지 않는다. 팀원은 [팀원별 보고 안내](../../members/README.md)에 따라 본인 상태만 갱신하며 [현행 작업 선택 원장](../../design/lesson-registration/WORK-CONTEXT.json)에서 본인 TASK 입력을 선택한다.

이는 전체 TASK-058 종료, 신규 업무 배정, 구현 재개, 직접 IF ACK, 외부 실행, 설계/제품 수용 또는 공식 제출 완료 승인이 아니다. 팀 공지의 실제 전송 및 수신은 별도 확인한다.
