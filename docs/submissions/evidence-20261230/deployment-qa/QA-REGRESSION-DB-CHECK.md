# Actual database readback – 2026-12-30 11:31 KST

DevCell01, e0de0c13, scoped read-only PostgreSQL over configured TLS through running API; SSM command 3afe1f62-07f6-4347-842c-f52edd105959 SUCCESS. Only two newly created QA records were read; no DB or platform write.

| Test record | Version | Draft | Latest | Applied | Materials |
|---|---:|---|---|---|---|---:|
| 84c75d80-560a-416d-a76b-e54e6368e391 (synthetic internal QA lesson) | 6 | title present, 1 package, 65,000 KRW, 50 min | title present, 1 package, 66,500 KRW, 60 min | false | 0 |
| 66196531-41f2-4857-89f4-4bebd828bfcc (Soomgo import QA) | 1 | title missing; 0 persisted packages, no amount/minutes | false | true | 0 |

The first row independently corroborates direct-save, conflict resolution and corrected 60-minute latest version. The old draft remains independently persisted; this is not evidence that the latest save was lost. The second row confirms the freshly imported profile has draft and applied reference but no saved latest lesson, title, or package values. UI default empty product editor is not a populated persisted product. Price/quote mapping is not confirmed; profile and quote targets should be distinguished.
