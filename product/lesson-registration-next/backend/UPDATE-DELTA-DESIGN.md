# General field-level UPDATE and platform mapping

## Current local implementation (2026-12-30)

The standard UI does not generate a price-only scope. After login and exact linked
detail W02, W01 uses the account-scoped, fresh current observation rather than
the previously saved applied value for ordinary structured updates. Prompie
already requires the full curriculum field observation; Soomgo and Kmong now
require a fresh observation too. W02 status and field presence are distinct:
Kmong nested unknown/absent fields are not reported as present. The lesson's
latest snapshot is never overwritten by this read.

For Kmong's verified unpublished editor route, W01 prepares the exact changed
description, search keywords, FAQ, package description, amount, duration, class
count, work days, revision count, and classroom inclusion fields for one native
edit/save, where the mapping and ownership/identity can be proved. The worker
rechecks observed before values and package identity, then independently checks
persisted after values. Title-only uses its separately verified native title
dialog; simultaneous title plus other fields, category change, package identity
change, media update, and published editor save/delete remain outside this
new delta route until independently verified. Unknown effect recovery stays
separate: no automatic price-only fallback, no duplicate write. No actual
platform write is claimed by these local fixture tests.

## Reference mapping audit

| Platform | Reference | Bound candidate rules | CODE | optional USER |
|---|---:|---:|---:|---:|
| Kmong | 14 | 39 | 39 | 0 |
| Soomgo | 4 | 34 | 18 | 16 |
| Prompie | 3 | 14 | 14 | 0 |
| Mule | 2 | 4 | 4 | 0 |
| HipHopPlaya | 3 | 15 | 3 | 12 |
| HipHopLE | 3 | 9 | 7 | 2 |
| Total | | 115 | 85 | 30 |

All 115 candidate rule bindings match a current reference input action; all
declared common source paths exist in the current DB lesson-content contract.
This is not proof that every native platform control has been captured or that
every operation is executable. The 30 USER fields are optional platform
preferences (e.g. notifications, board polls, Soomgo request preferences).
The live support policy remains per platform and purpose. No new requests
to HipHopPlaya/HipHopLE were made. Soomgo frequent quotes, Mule and board
write routes, additional Kmong editable fields and published write routes require
separate reference/owner/readback evidence.

## Local verification

- Backend targeted regression: 143 passing (including actual W02/W01/W03 API
  orchestration with synthetic external observation/worker response, changed
  description+amount and no-change requery); earlier native browser fixtures:
  82 passing. Reference audit replaced stale archived planning file assertions.
- Frontend: 31 unit and 37 browser regression tests passing; ESLint passed.
- Local runtime: 15 changed product source files backed up and hash-checked;
  backend and worker restarted with no active external work. Frontend, health,
  readiness returned 200; worker healthy. No AWS deployment, DB migration,
  external writes, or new restricted-site requests.

## Follow-up local QA (16:43–16:49 KST)

- Actual W02 work #186 confirmed the linked editor and exposed 26 typed native fields.
- W01 #192 still contained a price-only field because unsubmitted tab session selection from the older UI was restored. Migration now removes that obsolete implicit scope, invalidates old preparation, and requires a new preparation. Accepted or uncertain submissions retain their original scope. Browser regression reproduced old session restoration (4/4 passed).
- Actual W01 #194 and #196 no longer contained a price-only field. The observed editor had online selected and offline deselected while the already imported common location contained those same facts; the saved latest represented online at package level. Comparing native fields gave no differences. No external write was made. A public display without a location label is not proof of stored absence.
- For exactly one package and explicitly observed online=true/offline=false, reverse conversion now maps the mode into the package schedule location as well as preserving the original common location source. Multiple-package association and ambiguous location remain unresolved. Existing saved records are never overwritten automatically.
- W01 recording now preserves the read work ID and ordinary no-change decision. Final focused backend regression 47 passed; the other three platform regression suites (Mule, HipHopPlaya, HipHopLE) 31 passed without real network requests. Local backend restarted; worker retained; health and readiness 200.

## Historical explicit price recovery contract (retained, not the default)

## General contract

A platform entity has an authenticated owner and an exact external target, a pinned
Reference generation, and field identities. The general UPDATE contract compares:

1. **Desired**: typed, validated conversion of the current saved common lesson.
2. **Current**: fresh, independent authenticated observations of the same target
   and exact reference fields.
3. **Diff**: for each requested comparable field, one of unchanged, different,
   or unverifiable. An unverifiable field is not silently omitted from general
   UPDATE. A difference is not itself authority to write: show before/after and
   get user approval for the exact executable delta.

An explicit subset is a separate user-selected intent. W01 target
`update_fields` lists the exact Reference field identities requested; absent
means ordinary full UPDATE. Only independently supported subsets are accepted.
This iteration supports exactly one field: `KMONG-P08.3.1-F04` (one-package
total amount, VAT included). General UPDATE and other platforms retain existing
full conversion/validation until their typed observation and native compare/SET
adapters are implemented.

## Initial verified scope: single unpublished Kmong package amount

W01 price-only requires a fresh exact linked-detail W02 (15 minutes maximum,
after prior completed writes, not invalidated by a newer failed read). It must
observe an authenticated owner-list draft status, exact listing title/category,
and exactly one package name/typed positive amount through dedicated read-only
pinned grade-zero controls; other grades must be absent and the same observation
must repeat stably. Unknown price or identity is a blocker; prior broad
readback is not accepted as this new proof version.

Convert the saved latest price and package identity with the active Reference;
validate the selected amount and identity only. Unrelated preparation
supplements or media are not part of this explicitly selected scope. If actual
amount equals desired, W01 reports `update_status: no_change`, no executable
goal and no external write; no historical result is rewritten. Otherwise W01
reports one actual→desired diff and `update_status: ready`. A blocked scope
reports `update_status: blocked` with the normal error.

At W03 acceptance and claim admission revalidate the durable evidence,
Reference, lesson version/digests, exact external target, and immutable prior
terminal END proof. Any in-flight request/claim, unresolved CREATE/DELETE,
foreign owner, or successful external effect with unreflected applied state
continues to block. An ended UNKNOWN UPDATE with a recorded worker response
does not alone prevent a new explicit absolute SET approval. No implicit replay
or historical status rewrite occurs. The server pins `update_fields` in W01
and echoes it in W04; client W03 resubmits only the existing preparation ID and
target selection.

Native execution re-observes exact current price and package identity before
effect, writes only that amount control (one save), then independently reads
persisted price and owner-draft identity again. A mismatch before writing is
NOT_REACHED; ambiguous post-effect is UNKNOWN and never automatically retried.
The external platform offers no atomic compare-and-set against an unrelated
outside actor, so timing/ownership/readback limitations remain explicit.

Only the same package amount is patched in applied content after claim-bound
confirmation; preserve other fields, materials, and histories, even if earlier
applied price differed from the newly observed actual price. No-op is an
observation, not evidence of a historic write. A prior preparation's supplement
is durably pinned for that approval only; general reprepare must revalidate
current inputs or explicitly offer a prior same-target, same-reference value
for user review (future capability, not silent replay).

## Remaining scope

Other Kmong fields, multi-package identity/index matching, media, public
listings, and other platforms still need exact typed observations, delta
classification, native targeted mutation, and independent post-write checks.
No broad support is inferred from a working one-field capability.
