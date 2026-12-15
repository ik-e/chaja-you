# V09 integrated DB review candidate

Status: REVIEW ONLY — NOT DEPLOYED. Base 271f9c7171774d188ba736466d7c962736d381fa. Existing design.json and schema.sql, previous releases and main unchanged.

Four physical tables / 33 columns unchanged. This separate integrated candidate points to V09 lesson content, V05.11 six-platform reference candidates and V17 operations with the target-storage writer overlay. Namespace isolation avoids old Group/Location and platform definitions colliding. StoredSettings unchanged. Taling reference is explicitly HOLD, not a migrated V05.11 data file.

schema.sql is a fresh-schema repair candidate: removes duplicate/corrupted lessons/platforms fragments and bare dollar delimiter (L13), restores applied shape checks, changes materials shape and validates exact row-rooted object pointers, changes the reference top-level guard to an array. Existing operations tail preserved byte-for-byte. These are partial SQL guards; full schema, ownership, secret-free storage, exact history, scope, and atomic transactions require trusted writer verification. NO PostgreSQL execution available, so B01/L13 are not closed.

operations-target-binding.json maps 12 already-existing TASK/END kinds to target associations. No new action, table or duplicative operation data field. Actual API/service contracts and projections must be bound by their owners; no runtime version allocated.

Validation: 12/12 focused static integration checks. Earlier exact two schemas and six candidates passed local Draft 2020-12; 917 source/reference regression checks; 442 content/material checks + 2205 price cases. These do not validate real database transactions, browser execution, complete 185 adapter transforms, or all input constraints. 79/185 earlier machine-checkable constraints remain partial; 28/185 locator candidates (7 contain type/mapping gaps); no concrete writes; 106 constraint-check gaps. Standard validation of the new combined schema and actual PG execution remain required. Preserve old material targets/history and ambiguous source facts; no actual migration.

Remaining blockers: B01-B06 and L13, actual writer/API bindings, platform condition/effect/identity evidence, exact ownership and historical protection, full regression and independent team review. The variable class duration and distinct prices per offer limits remain scope decisions.
