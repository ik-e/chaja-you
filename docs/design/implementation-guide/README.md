# 현행 구현 설계 문서

정본: [IMPLEMENTATION-BASELINE.json](../api/IMPLEMENTATION-BASELINE.json).
사람용 문서는 자유롭게 작성하며 생성기 사용을 강제하지 않는다.

- [시스템 아키텍처](01-ARCHITECTURE.md)
- [데이터베이스](02-DATABASE.md)
- [API 명세](03-API.md)
- [모듈 인터페이스](04-MODULE-INTERFACES.md)
- [시스템 처리 흐름](05-SYSTEM-SEQUENCES.md)
- [AI 활용 및 런타임](06-AI-RUNTIME.md)
- [검증 기준](07-VERIFICATION.md)
- [문서 의존 관계](document-links.json)

문서 또는 원본 변경 시 연결된 문서의 영향과 의미를 검토하고 필요한 내용을 수정한다.
변경 영향이 없더라도 검토 후 해당 blob을 갱신한다. 경로와 blob은 git hash-object로 확인하며 고정 원본은 git rev-parse REV:PATH로 확인한다.
CI는 등록 누락, 원본 존재, 기록된 blob 일치 여부만 확인한다. 의미적 일치나 구현 검증을 보장하지 않는다.
초기 등록은 기존 문서의 현재 상태를 기록한 것이며 새로운 의미 검토 완료를 뜻하지 않는다.
과거 제출물 및 프로젝트 상태 생성기는 별도 유지한다.
