# Deployment QA regression – Part 3 (2026-12-30 11:24–11:27 KST)

Development release e0de0c13. Actual deployed UI.

- QA-16 (Soomgo): clicked manual login request once, then fresh list succeeded at 11:24 without any additional login. One profile card, display title present, "프로필 열기" link, "프로필 확인 상태: 등록 확인됨", unlinked count 1. The platform identifies the target as "고수 공개 프로필". No automatic popup was observed. **PASS** for persistent authentication, list and platform-specific card.
- Selected the single profile and clicked import once. UI reported "1건 가운데 1건을 가져왔습니다" and "새 레슨 편집본을 만들었습니다". New internal lesson 66196531-41f2-4857-89f4-4bebd828bfcc opened directly into editable draft. Existing external profile introduction appeared in 상세 소개, but lesson title, product name, description and price were empty. **PASS** for import and directly opening new draft; **PARTIAL** for field mapping. The source is a profile, not a quote or standalone lesson; do not invent lesson pricing or title. Separate frequent-quote target is not shown and remains unverified; avoid implying it was imported.
- QA-17 (Prompie): selected curriculum platform and started one manual authentication/list request. Pending result.
- No external write or request to HipHopPlaya/LE. Kmong remains untouched until natural expiry check.
