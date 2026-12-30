# Kmong V15 local CRUD QA — 2026-12-30

Scope: local Chrome http://127.0.0.1:15176, source 7cfd7990, Reference V15. One newly created test draft only; no publication, no pre-existing listing changes, no AWS deployment.

| Stage | Evidence | Result |
|---|---|---|
| Image upload | F01 201; local S3 OPTIONS 403 with current frontend origin 15176 absent from CORS allowlist (only 15173 origins). Added exact local origin; OPTIONS 200 and UI upload complete. | PASS after local configuration correction |
| Internal creation | L01 #208, L05 #218, lesson f617dbd1-bc6a-47fb-9199-875368119ef6 | PASS |
| W01 CREATE | #216 blocked by description length/preparation/classroom; #220 still blocked by prep/classroom; #222/#223 executable after identical test-only supplements | PASS with workflow defect |
| W03 CREATE | #224 / goal END #229 / END #231: confirmed external CREATE and applied update, returned https://kmong.com/gig/1024612 | PASS |
| Fresh external list | W02 #232 / END #236, exact listing shown as approval-before | PASS; still an unpublished draft |
| Detailed observation | W02 #238 / END #242: price [150000], materials included [true], classroom included [false], online place Zoom; import comparison showed no importable changes (no duplicate created). | PASS for these observed fields; not a proof all reverse mappings work |
| UPDATE input | L05 #250: 160000, changed description, Google Meet; no image mutation | PASS internal save |
| UPDATE prepare | W01 #252 / response #253: preparation too short and classroom unconfirmed despite unchanged external values; repeated original supplement via W01 #254 / response #255: WRITE_PLAN_UNAVAILABLE. Exact conversion replay shows all 3 desired changes observed and supported. | FAIL before external UPDATE; no W03 update sent |
| DELETE | Deferred to preserve the exact disposable draft for retest after the above blockers are corrected. | NOT RUN |

## Confirmed defects
- Local storage CORS allowed the old frontend port, not current 15176. Exact-origin runtime correction only, no wildcard or AWS change. Initializer/recreation consistency still needs verification.
- W01's platform-only supplement is not retained in lesson latest, even when it was already deliberately used for CREATE. On UPDATE, unchanged native preparation/classroom values should be preserved by evidence instead of demanding repeated input. The current UI exposes a text field for a boolean and raw `false`, and repeated preparation. Input corrections belong in lesson input, approval only displays changes.
- CREATE confirmed and applied updated, but the sole cover-image material has only `/latest/lesson` and no `/applied/0/content/lesson` target (lesson version 4). `change_work.py:_apply_text` returns `replace(lesson, applied=applied)` with no material association; `kmong_delta.py:unchanged_media` compares latest vs applied assignments and returns false. Local replay also reports the cover-image conversion unresolved, despite the image remaining attached unchanged. Do not assume same image bytes just because URLs/title match; retain source binding with confirmed uploaded/readback evidence and preserve native images for text-only changes. No DB manual repair or false positive override performed.
- Connected registration's import button is still shown even when no changes; list remains visible but other import buttons disabled while target import is underway. Review and correct unnecessary actions separately.

No later external write or deletion was attempted. #1024612 is intentionally retained only as the disposable QA target.

## Retest after fixes — same temporary test item

- Local actual frontend bind: `chaja-you-local-qa-e0de0c13`; backend/worker manual QA bind. No AWS deployment.
- CORS initializer now uses an explicit configured loopback origin list; local runtime override retains approved 15173 origins plus 15176. Runtime OPTIONS 200; upload succeeded.
- Independently downloaded test cover PNG: HTTP 200, 652x488, 5,494 bytes, SHA256 matched both initial fixture and approved W01 SHA256 exactly. Fixed confirmed CREATE association for only typed and actually transferred cover/detail images. Existing test row alone was repaired from version 4 to 5 using exact approval/confirmed outcome/hash proof, without claiming a new external effect or changing prior operation records.
- Preparation guide and short preparation items are distinct native controls: F07 min 50 chars and F03 max 50 per item. Adjusted forward/inverse mapping and editor field, and routed classroom conflicts to the real editor field rather than a supplement textarea. Existing test input corrected through Chrome.
- W01 #268 / response #269 executable, exact changed IDs: service description, online meeting place, amount. No cover image in update plan. W03 #270, END #275 and #277 SUCCESS; fresh independent W02 #284 / END #288 confirmed description exactly equal to latest, price [160000], meeting place Google Meet, original cover CDN URL unchanged. No remaining importable difference.
- W03 DELETE #292: goal END #297 and work END #299 SUCCESS. Independent W02 #300 / END #304: 11 to 10 listings, #1024612 absent, other 10 URLs exactly equal, no new URL. Internal lesson remains, applied links removed, source cover retained. No published listing changed.
- Native own-list read-only check for existing #775029: edit form contained 4 cover images and one detail image; detail CDN resource HTTP 200, JPEG 2000x1500, 677,050 bytes. This proves retrieval of the exposed image file, not equality to unavailable pre-upload original. I01 #306 read-only copy trial still waiting on login at time of record; no external write requested.
- Auth log: four native refresh POST attempts to exact kid.kmong.com refresh path blocked by read_only method_not_read, then list GET 307. Existing opt-in renewal only supports development foreground READ with verified proxy and retained consent; local IMPORT not eligible. This is a separate unresolved issue; do not classify cookie expiry or remote platform denial.
- Frontend: linked item label distinguishes external change import, warning modal confirms video original cannot be imported, duplicate modal guard. Lesson and landing now use four stages: lesson writing, platform selection/login, approval, results. Work view retains three stages.
- Regression: 93 backend tests plus explicit independent preparation field regression passed; frontend lesson/form/preflight 26 passed, import/platform/onboarding 53 cases (52 initially passed; obsolete price-only expectation changed to ordinary observing update, card suite rerun 13/13). Lint passed. Actual external CRUD C/R/U/D complete. Detail file direct retrieval complete, actual I01 private-storage copy pending reauthentication.
