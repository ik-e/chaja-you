# CI 및 실제 개발 배포 기록

- 2026-12-29 실제 개발 배포 5bb1dd1b3976d63eaf3fa9a98537bb91c1286eaf: [배포 실행](https://github.com/ik-e/chaja-you/actions/runs/52417100021), deploy_dev 성공, 배포 직후 health/ready HTTP 200 확인 기록.
- 다음 후보 acdf410cc1db2abccd405c3567b98e41eeef00bd: [후보 제품 CI](https://github.com/ik-e/chaja-you/actions/runs/52429075939) 성공; [개발 브랜치 제품 CI](https://github.com/ik-e/chaja-you/actions/runs/52431630743) 성공; [오프라인 배포 검증](https://github.com/ik-e/chaja-you/actions/runs/52431630557) 성공(이미지 발행 및 실제 배포 job skipped).
- [후보 이미지 발행](https://github.com/ik-e/chaja-you/actions/runs/52433008908)은 11:41 KST 조회 시 queued, job 없음. **실제 후보 배포 완료로 기록하지 않는다.**
- [12/28 제품 CI](https://github.com/ik-e/chaja-you/actions/runs/52291516946)와 [당일 개발 배포](https://github.com/ik-e/chaja-you/actions/runs/52293064912) 성공 기록도 참조 가능.

부하 fixture 원시 CI 링크는 [부하 보고서](../load/README.md)에 단계별로 보존한다. CI 통과는 외부 실사이트 작업 성공 또는 전수 사용자 검증을 의미하지 않는다.
