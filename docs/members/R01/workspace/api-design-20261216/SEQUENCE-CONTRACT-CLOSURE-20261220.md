# Sequence contract closure — logical baseline
Sources: SERVICE-API-DETAILED-CONTRACT-20261220.md (076fc372), SERVICE-API-SEQUENCE-DATA-20261220.md, SYSTEM-SEQUENCES-20261220.md. This supplement resolves the eight connection candidates at logical level; existing public contract takes precedence. A05 added; no new table. Settings lifecycle contract governs session changes.

| Flow | Required internal contract / invariant |
|---|---|
| A01–A04 | Existing AUTH-DETAILED-CONTRACT governs proof, session, retirement and logout. Cleanup obligation references account/work, not credentials. |
| L01–L07 | Existing sequence data mapping retained; snapshot/material mutation atomic, owner and active checks inside transaction; read projection excludes internal record IDs. |
| P01 | Stable ID = earliest retained row ID in exact homepage_url group, including null-reference rows. Never change anchor when reference first appears. Current generation = maximum valid reference.version; missing evidence unverified. Historical row IDs resolve to same group. Migration must verify group uniqueness and existing references before enabling. |
| W01 | P2 returns snapshot plus purpose-specific SupportFacts{availability,reason_code?} from same group/generation; missing evidence unverified. Only supported and validated plan may be executable. D2 review projection separate from executable plan; approval binds exact URL, expected changes, effects and pins. |
| W02 | READ scope union platform_list(platform_id), linked_detail(platform_id,lesson_id,url), external_detail(platform_id,url) for authorized internal reread only. URL from owned applied or verified source READ. CREATE scope separately carries lesson_id/platform_id without URL. |
| W03 | D8 AccessDecision{state:available/interaction_required/denied/unknown,reason_code?}; work control owns interaction grant and expiry, D8 reobserves account/permission before resuming. No credentials in payload. Before write require current approval, access, scope, claim and send evidence. |
| W04 | Durable valid END wins; otherwise live work control provides accepted/running/interaction_required and scoped viewer grant. Lost ownership or contradictory records -> 503 and independent S04 reconciliation; GET never triggers external action. |
| I01 | Reverse mapping input verified field IDs/values/evidence references and pinned reference; output Content, Materials, unmapped fields, errors. Only deterministic evidenced mappings; unsupported/ambiguous values omitted, insufficient identity or meaningful content blocks save. No external write. Destination null allocates server UUID and applied-only row; existing destination preserves draft/latest. |
| W03/I01 | Within same transaction insert goal END to allocate record_id, then scoped applied/material mutation, commit together. On rollback record failure separately; on unknown reread existing records, never repeat external write. |
| S01 | Exclusive scheduled run, platform/scope inventory, observed evidence and coverage, candidate validation, guarded version insert; partial evidence cannot become NO_CHANGE. |
| S02 | Failure feedback identifies group, generation, scope, evidence and send state; restore only confirmed usable previous version as new version; unresolved scope held; notice advisory. |
| S03 | Resource identity/work/owner/deadline -> revoke input, stop new commands, dispose, record outcome and notify on failure; no effect replay. |
| S04 | Durable accepted goal inventory and claim/END facts -> exclusive recovery, safe read-only evidence if available, missing END reconciliation, representative END only when complete. |
| S05 | Existing observability contract; bounded telemetry separate from business evidence. |

## Existing integrated contract routing (22 flows)
Use MODULE-INTERFACES-V04 identifiers as internal references, not new APIs. Public sequence and detailed contract override legacy Q mappings. Operations V03 supplies durable facts; AI runtime/guardrails apply only at their existing gates.
| Flow | Integrated contract route |
|---|---|
| A01 | identity + auth + Operations |
| A02 | identity + auth |
| A03 | identity + lesson + work control cleanup + Operations |
| A04 | auth + work control interaction revocation |
| L01 | lesson + Operations |
| L02 | lesson + lastObservation |
| L03 | lesson + lastObservation |
| L04 | lesson + Operations |
| L05 | lesson + Operations |
| L06 | lesson + Operations |
| L07 | lesson + Operations |
| P01 | reference P1/P2 + getSupport |
| W01 | lesson + P2 + D2/D3 + AI A2 conditional + Operations |
| W02 | work control + D8 + D1 + D7 + Operations |
| W03 | work control + D8 + D4/D5/D6 + D7 + L6 + Operations; specialist AI only existing gate |
| W04 | work control getState/projectGoal/aggregate + Operations |
| I01 | work control + D8/D1/D7 + deterministic reverse mapping + L6 + Operations |
| S01 | reference P2/P3/P4 + AI MA conditional + Operations + incident N1 |
| S02 | reference P3/P4 + incident N1 + Operations; specialist stays in W03 |
| S03 | work control cleanup + Operations + incident N1 |
| S04 | work control + D1/D7 authorized read + Operations |
| S05 | OBSERVABILITY-V01 only; incident notification as configured |
| A05 | identity/auth + account settings gate + Operations + S03 purge obligation |
| S06 | account settings + work control + D8/D1/D7 + Operations |
| S07 | account settings + reference session policy + D8 + profile lock + Operations/telemetry |
All effect-capable commands, including autosave-triggering input/navigation, require committed claim and current approval/ownership before first possible effect. Unknown boundary crossing forbids additional writes. This routing is a logical index, not proof of every message or runtime behavior.
## Remaining implementation evidence (not new design scope)
Concrete reverse mappings require actual platform reference fields and R04 mapping evidence; do not invent mappings or mark IMPORT supported without them. Physical DB V11 and anchor migration, runtime ownership/locking, actual remote viewer and platform CRUD remain unverified. R04 applied_diff projection is resolved in INTERNAL-CONTRACT-RESOLUTION-V01.md; Operations sequence mapping and payload rules are in OPERATIONS-SEQUENCE-CONTRACT-V03.md. Schedule timezone and internal notification transport are proposed defaults in system sequences, not separately approved. This document does not claim all 25 sequences or every message independently verified.
