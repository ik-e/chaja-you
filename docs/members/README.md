# 팀원별 문서 및 현재 진행 보고

**[CURRENT](../../CURRENT.md)** 는 R01의 운영 상태·공식 활성 TASK·승인 범위 정본의 사람이 읽는 화면이다. 팀원은 본인의 최신 진행 보고를 다음 파일 하나에 갱신한다. 공식 TASK 상태와 별개이고 미보고는 미착수를 뜻하지 않는다.

| 담당 | 최신 진행 보고 (본인만 수정) | 기존 기록 |
| --- | --- | --- |
| R01 | [progress.json](R01/progress.json) | [일일 기록](R01/daily/README.md) |
| R02 | [progress.json](R02/progress.json) | [일일 기록](R02/daily/README.md) |
| R03 | [progress.json](R03/progress.json) | [일일 기록](R03/daily/README.md) |
| R04 | [progress.json](R04/progress.json) | [일일 기록](R04/daily/README.md) |
| R05 | [progress.json](R05/progress.json) | [일일 기록](R05/daily/README.md) |

전체 요약은 저장소 루트의 `python tools/member_status.py` 또는 [project-docs-check 실행 결과](https://github.com/ik-e/chaja-you/actions/workflows/project-docs-check.yml)의 최신 main 실행 Summary에서 확인한다. `--owner R03`은 해당 담당자만, `--check`는 형식과 TASK 연결을 검사한다. PR/브랜치에서 작성한 미병합 보고는 main 요약에 아직 반영되지 않으며 해당 브랜치에서 확인한다. 팀원에게 공유 대시보드/다른 owner 파일의 직접 수정이나 새 PR 일괄 생성을 요구하지 않는다.

## 최신 보고 작성 방법

`reported_on`은 작성일(YYYY-MM-DD), `origin`은 작성자 또는 위임 근거(예: "R03 직접 보고"), `work`는 현재 보고할 작업 배열이다. 비어 있는 초기 보고는 날짜와 origin을 null, work를 []로 둔다. 날짜가 있는 빈 work는 보고된 진행 항목 없음이다. 아래는 형식 예시이며 실제 업무 보고가 아니다.

```json
{
  "schema_version": 1,
  "owner": "R03",
  "reported_on": "2026-12-03",
  "origin": "R03 직접 보고",
  "work": [
    {
      "task_id": "TASK-061",
      "status": "working",
      "summary": "업무 API 계약 검토",
      "next": "관련 담당자 IF 확인",
      "blockers": [],
      "evidence_refs": []
    }
  ]
}
```

- 상태: working(진행 중), waiting(대기), blocked(막힘), reported_done(완료 보고), paused(보류). 막힘은 사유, 완료 보고는 근거를 연결한다.
- 여러 작업은 work 배열에 각각 기록한다. 본인 TASK만 지정하며 별도 진행 보고는 task_id=null 또는 본인 비활성 TASK를 표시할 수 있다. 이는 신규 배정이나 구현 재개 승인, TASK 완료 또는 외부 실행 허용이 아니다.
- evidence_refs는 기존 저장소 파일 경로 또는 고정 GitHub commit/blob/tree 링크, PR 링크를 사용한다. 링크는 보고 근거이며 독립 검증 판정이 아니다. 공개 저장소에 인증정보·개인정보를 기록하지 않는다.
- 실제 진행/막힘/다음 계획이 바뀔 때 최신값만 갱신한다. 상세 결과·검증은 본인 TASK/실행 근거, 시점별 기록은 daily/에 보존한다. 불필요한 중복 보고는 만들지 않는다.

## 기존 팀원 기록

개인별 디렉터리는 역할 ID를 사용하고 `daily/`에 날짜별 업무 상태를 남깁니다. AI의 기획·조사·실행 결과는 [AI 산출물](../artifacts/README.md)에 구조화하고 [TASK](../../TASK.md)에 따라 기록합니다. 담당자가 해당 원본을 갱신합니다. 제출받은 원본은 `originals/`에서 보존합니다.

- [팀 아이디어 Inbox](../ideas/README.md) — 팀원이 미확정 아이디어·가설·개선 제안을 남기는 공유 입력 공간
- [일일 상태 템플릿](templates/일일_상태_템플릿.md)
- [R01](R01/README.md) · [R02](R02/README.md) · [R03](R03/README.md) · [R04](R04/README.md) · [R05](R05/README.md)
- [템플릿 라우트](templates/README.md) · [제출 원본 보관](originals/README.md)
- 공용 협업 기준: [팀 헌장](../charter/팀_헌장.md) · [문서 관리 규칙](../문서_관리_규칙.md)
