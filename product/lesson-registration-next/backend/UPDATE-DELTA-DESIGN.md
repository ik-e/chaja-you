# Explicit field-level UPDATE delta (development capability)

## General contract

A platform entity has an authenticated owner and an exact external target, a pinned
Reference generation, and field identities. A future general UPDATE compares:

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
