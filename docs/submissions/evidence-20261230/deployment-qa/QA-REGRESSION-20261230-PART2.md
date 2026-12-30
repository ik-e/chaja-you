# Deployment QA regression – Part 2 (2026-12-30 11:16–11:24 KST)

Release: e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f (DevCell01). Same isolated internal QA lesson 84c75d80-560a-416d-a76b-e54e6368e391. Actual deployed UI in Edge; no external CREATE/UPDATE/DELETE or requests to HipHopPlaya/LE. The external Kmong natural-expiry test is separate, still pending.

| Case | Actual observation | Verdict |
|---|---|---|
| QA-22 | User directly signed into Edge; same authorized account displayed 5 lessons and the exact QA lesson; previous unauthenticated protected URL redirected to login. | PASS for login/protected route; cross-account isolation/logout not run |
| QA-06 | Focused amount 66000 was saved by clicking Save directly, without tab/blur first. Reload displayed 66,000. | PASS (UI) |
| QA-08 | Two tabs loaded 66,000; first saved 66,500; second attempted 67,000. Conflict dialog compared both values and explicitly stated automatic merging would not occur. Loading server content displayed 66,500; duplicate tab closed. | PASS (UI) |
| QA-07 | Added second in-person place (서울 관악구), kept original online place and Monday 18:00–19:00 time; removed second place without removing time. Added preparation item and second product, then removed product 2; product 1 retained 66,500, 50 minutes, preparation and schedule. | PASS (independent controls, UI) |
| QA-05 | Save and preflight at 50 minutes showed "1회당 수업 시간: 최소 30 · 최대 540 · 30분부터 15분 단위 조건에 맞춰 입력해 주세요." Changed to 60, saved and checked again; offending item disappeared (Kmong platform-specific items 5→4). | PASS (correct rule and reason) |
| QA-09/10/11/12 | Preflight separates immediate lesson corrections and collapsed platform-specific input needs; 6 platforms selectable, clicked internal preparation only. Result 3/6 approval-eligible: Prompie, HipHopPlaya, HipHopLE. Kmong blocked for missing/insufficient data; Soomgo blocked unsupported operation; Mule blocked unverified operation support. Ineligible checkboxes disabled; approval action disabled pending confirmation. Did not approve any external work. | PASS for multi-platform result and validation gates; W03 actual execution NOT_RUN |
| QA-03/04 | Synthetic PNG/MP4 fixtures available locally, but browser file chooser requires permission for file URLs; permission not confirmed at time of writing. | BLOCKED: browser tool access, not evidence of product defect |

Notes: PREP is internal and explicitly states no data is sent to external platforms. The two HipHop platforms were not requested externally. The wording "숨고을"/"프람피을" in preflight is a minor copy issue. No unrelated lessons or external listings altered. Further actual platform login/read/import, materials and workflow QA remain; no overall pass claimed.

