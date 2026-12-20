# Operations sequence contract V03
Logical design; supersedes legacy Q request mappings and V01 payload projection blockers for current sequences. Sources: OpenAPI 17.4.1, service sequences/data, system sequences S01–S07, internal contract resolution, DB V12 candidate, Operations V02. No new table or idempotency key.
## Request/response inventory
Action = sequence ID, uppercase; record only validated safe projection. REQUEST input and RESPONSE result below; all recorded HTTP responses include http_status, safe code, and result or error. Ordinary successful GETs not recorded; exceptional GETs record safe identifiers/code only when business-relevant, otherwise telemetry.
| Action | Policy | REQUEST data | RESPONSE result |
|---|---|---|---|
| A01 | record verified account events | request_id, no proof | account_id, created boolean, login outcome |
| A02 | exception only | request_id | error |
| A03 | record | request_id | retired boolean, affected lesson IDs, cleanup obligation |
| A04 | record authenticated event | request_id | cookie-clear response issued, cleanup obligation if any; not proof client cleared |
| L01 | record | request_id,snapshot_type | lesson_id, mutation |
| L02 | exception only | request_id | error |
| L03 | exception only | request_id,lesson_id | error |
| L04 | record | request_id,lesson_id | mutation, snapshot=draft |
| L05 | record | request_id,lesson_id | mutation, snapshot=latest |
| L06 | record | request_id,lesson_id | retirement outcome |
| L07 | record | request_id,lesson_id | mutation or no-op |
| P01 | exception only | request_id | error |
| W01 | record | request_id,operation,targets | preparation basis below or non-executable result |
| W02 | record | request_id,targets | work_id, accepted |
| W03 | record | request_id,preparation_id,selected targets | work_id, accepted or prior work reference |
| W04 | exception only | request_id,work_id | error; never viewer URL |
| I01 | record | request_id,source work_id,exact selected platform_id/url/destination tuples | work_id, accepted or prior work reference |
| S01 | actual run | run_id,trigger,platform/scope inventory | run accepted or skipped reason |
| S02 | actual incident/recovery run | run_id,feedback reference,group/scope | accepted or historical/held |
| S03 | business cleanup obligation only | parent work/account reference,resource opaque ID,reason | cleanup outcome or accepted |
| S04 | recovery of existing work | no new business REQUEST; reuse accepted work | no new acceptance; reconcile existing TASK/END |
| S05 | telemetry only | none | none |
| A05 | owned settings change | request_id | committed setting and consent evidence; purge obligation on withdrawal |
| S06 | owned daily system-origin observation | request_id, local_date, exact linked goals | W02 read projection and failed attempts |
| S07 | owned maintenance activity or failure | platform anchor, policy version, activity time | verified activity, expired or unknown; no credential data |
A01 failed unverified identity and A04 unauthenticated cookie cleanup use security/system logs without credential or claimed account identity. Verified A01 record uses same account_id on REQUEST/RESPONSE after account resolution; no null-to-account cross-reference needed. S01/S02 system records account_id null; user-specific failure evidence remains owned and sanitized before system handoff.
## Physical envelope and references
Reuse operations(id,account_id,version,type,action,record_refs,data,created_at). REQUEST/TASK action nonnull, RESPONSE/END null. RESPONSE first ref REQUEST, END first ref TASK, same owner/version. Request-driven TASK first ref accepted REQUEST. Additional refs explicitly named in data and present in record_refs; no forward/self/cyclic refs. Work ID = accepted REQUEST ID; preparation ID = W01 RESPONSE ID. REQUEST/RESPONSE/representative TASK committed together before 202. Same W03 selection or same I01 exact normalized tuple set returns original work ID, not a second acceptance; duplicate HTTP event may be telemetry. No new idempotency key.
## Task inventory and minimum projections
| TASK action | Input data | END result |
|---|---|---|
| EXTERNAL_WORK | operation,accepted request ref | goal END refs, operation, aggregate outcome |
| EXTERNAL_GOAL | goal_index,operation,exact target,reference row/version when known | goal_index, exact W04 result projection |
| CREATE_EXTERNAL / UPDATE_EXTERNAL / DELETE_EXTERNAL | goal_index,scope_key,platforms_version,execution_claim=true,goal task ref,approval ref | send_phase, confirmed effect facts, safe evidence refs |
| OBSERVE_REFERENCE | run_id,group,scope,base row/version/digest | coverage, result_code, observed/changed scope,evidence refs,new row/version if confirmed |
| REFERENCE_RUN | run_id,trigger,scope inventory | scope END refs, result_code |
| RESTORE_REFERENCE | group,scope,failed and prior version refs,evidence refs | new row/version/digest or failure |
| REFERENCE_INCIDENT | group,affected scope,failed version refs,evidence refs | closure only with latest same-scope ordinary-path resolution evidence |
| CLEANUP_RESOURCES | parent work/account ref,resource ID,reason | disposed/failed/unknown, safe error |
Only independent durable facts require TASK; D8, AI calls, conversion, verification and material mutation otherwise included in existing result/basis or telemetry. Incident open = TASK without valid closure END; unknown query or overlapping open incident blocks normal path. No synthetic closure on new version save. System incident IDs do not expose private user evidence.
## Payload rules
END data exactly {outcome:SUCCESS|FAILED|UNKNOWN,result?:object,errors?:array}; non-success errors required; result nonempty when facts exist. Goal result uses exact W04 operation-specific Result, including failed/not_reached/unknown and partial confirmed effects. END outcome maps confirmed goal and successful required internal mutation to SUCCESS; known failure/not_reached to FAILED; unknown external effect or unknown required mutation to UNKNOWN. READ partial with error is FAILED or UNKNOWN according to evidence, not empty success. Representative outcome UNKNOWN if any unknown, otherwise FAILED if any failure, otherwise SUCCESS. Preserve per-goal outcomes regardless aggregate.
W01 RESPONSE basis: owner derived from row; operation, ordered target list, executable subset, exact target URL for update/delete, approved PlanItems (field_id,binding,value,value_type,produced_by,sources,status,when_runtime_checks), pins (lesson_id,latest_digest,lesson_updated_at,platform_id generation row,reference_version,reference_digest,rules_blob, UPDATE target_url/applied_digest), changes, effects, expiry. Persist only executable values and safe typed fields; sources retain validated JSON pointers and necessary bounded credential-free business excerpts; raw prompts and provider payloads excluded; if required source cannot be safely retained block that target. Missing/errors use current API typed projections. If essential approved value cannot safely be persisted, mark that target non-executable; issue one preparation_id for the entire remaining executable subset, or omit it if none; do not silently drop. W03 rechecks exact basis and subset. Resolve operation and exact target identities from the referenced owned W01 RESPONSE; persist operation in accepted REQUEST and representative TASK, reject disagreement.
Business target URL allowed only validated HTTP(S), no userinfo, fragment, secret/signed/auth query or whitespace; preserve exact identity, never strip parameters to make a different target. Unsafe URL blocks identity-dependent acceptance/import/approval; READ items without safe identity are omitted and a scope-level safe error is required; never return an invalid URL or mark such a scope complete. Viewer URLs, grants, cookies, credentials, raw DOM, prompts, arbitrary provider bodies prohibited. Error projection code and allowlisted message, no raw exception. Field values restricted to validated reference/lesson schema and credential-free business values; recursive allowlist, no arbitrary JSON persistence.
## Reconstruction
W04: owned accepted REQUEST defines ordered goals. Read representative TASK/END and each goal TASK/END by request and goal_index. Validate one-to-one exact target identity, operation-specific W04 schema; for IMPORT compare platform_id/url and original destination from TASK to REQUEST, not generated result lesson_id; confirmed new destination requires UUID, existing destination must match, failed new destination remains null, claim END completeness. Missing/duplicate/extra/mismatch => 503; recovery S04 outside GET. No terminal result synthesized from telemetry. Live interaction from controller only. L02/L03: exact current applied group+URL, owned READ goal results, latest confirmed value per field and most recent failed attempt separately; changed only comparable previous confirmed review/student_requests; no observation record => omit. I01 source only confirmed unlinked item in owned ended READ, exact URL and platform group. Applied record_id references goal END in same transaction as applied/material mutation.
## Mutation evidence
L01/L04/L05 record selected snapshot and committed content/material digest (canonical JSON SHA-256), lesson_id and commit outcome; L04/L05 retain prior digest when available. L06/L07 retain affected scope and confirmed retirement/removal or no-op. Digests identify versions, not historical content reconstruction; no raw lesson duplication. Unknown commit must not be labeled confirmed.
## Machine validation boundary
Validate W04 goal projections against OpenAPI 17.4.1 ReadResult/WriteResult/ImportResult and assembled Work; validate preparation public projection against Preparation. Validate record envelope against DB V12 constraints plus owner/ref/goal semantics above. Internal basis and claim payload schemas remain implementation validation gates; do not claim schema coverage for them.
## Ownership and platform identity guards
Before creating representative or goal TASK, acquire exclusive work ownership and a transaction-scoped lock keyed by accepted REQUEST ID. Under lock reread existing TASKs; reuse exactly one matching representative or goal_index, insert only if absent, and hold on duplicate/mismatch. All writers including S04 must use this gate. Unknown commit: reread before insert; no external send until claim committed and current ownership verified. The existing unique external claim index remains mandatory; no new DB column/index assumed. Runtime lock/fencing tests required.
Stable platform anchor includes null-reference rows. Trusted platform writers must reject deletion or homepage_url changes of any retained anchor, including null-reference anchors; group lock and anchor recheck before publication. DB V11 currently guards only nonnull reference rows, so physical enforcement/migration is a release gate; do not claim DB invariant proven or modify DB baseline in this API PR.
## Verification limits
Logical projection and registry proposed; exact JSON Schema, R05 AttemptEvidence field allowlist, platform reverse mappings, physical V12 conformance and reconstruction fixtures remain to verify. No claim of runtime tests. Old Q IDs remain historical by record version. No automatic external write retry. S01–S07 labels are internal sequence IDs, not public endpoints.

## Settings and background observation amendment
A05 setting update and consent evidence are atomic; withdrawal fences new background access and durably records purge obligation. S06 uses owned REQUEST/TASK/END with system origin, daily occurrence dedup under account/platform acceptance lock and exact target inventory; reuse W02 field projection, preserve prior confirmed values on failed attempts. S07 TASK/END records safe verified activity timestamp when needed for restart, state transition or failure; routine metrics separate. S03 process release differs from retained profile purge. Never record cookies or raw browser data. See SESSION-LIFECYCLE-CONTRACT-V01.

## N01–N07 durable evidence closure
All records use existing envelope and owned references; no new column. A05 REQUEST records requested boolean; committed consent TASK/END records boolean, policy version and effective time atomically with settings. Withdrawal records cleanup obligation for retained generations; unknown commit blocks dispatch until reconciled. Same-value request does not create a new consent generation.
Profile creation TASK records platform anchor, consent TASK ref and retention deadline; END records confirmed creation time or failure. Authentication evidence TASK/END records profile creation TASK ref, confirmed auth start or verified extending activity time, policy version/digest and safe evidence refs. Unknown timestamps never inferred from record creation time. Refresh does not reset auth start or retention deadline. Cleanup TASK references exact profile creation TASK; retry same generation only. No credential or profile path stored.
S06 REQUEST records system origin, local_date, platform anchor and frozen exact goals. Under account/platform/date acceptance lock, reuse matching accepted REQUEST, hold unknown or inconsistent records. Use existing representative/goal TASK/END and W02 projection; S04 recovers incomplete occurrence by authorized read only. No missed-date replay.
S07 TASK records profile creation and consent refs, platform anchor, reference row/version, separate policy digest, permitted action/auth-check pointers and verified timestamp evidence refs. END records confirmed extending activity time only when proven, otherwise expired/unknown/failure with safe error. Every background command rechecks current consent and generation; no AI invocation. See lifecycle closure for dispatch gates.
