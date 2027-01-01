# Browser worker capacity and lifecycle candidate — 2027-01-02

Base c9cc1bf19180bc1f415f8a29b7ee20fe0531d3f7. No AWS deployment, actual provider calls, or new paid resources.

## Prior behavior and gaps

- The worker's account-scoped viewer was one owner/work browser but no worker-wide limit; max_sessions=None and retained idle/max both infinity. The readiness metric counted ready browser handles, omitting Chromium/Playwright startup, teardown and separate reference-inspection browsers.
- Native persistent profile is an account-isolated browser user-data directory (anchor 0), protected by private root and OS-level profile lock. Interactive login, D8 verification, W03 external actions and same-work recovery must remain bound to the same live context. No separate storage-state transfer or cookie extraction.
- Reference inspection launched separate isolated Chromium outside viewer capacity. Same-account profile conflicts were treated as busy and external read admission retried briefly; a capacity shortage was not represented distinctly.
- Retained processes kept provider session-only cookies alive and Kmong's confirmed-platform set for foreground renewal eligibility. This is different from authenticated browser state persisted on disk.

## Candidate policy

- One process-wide admission gate, default max 2, including each accounted context startup, active work, interactive login, pending cleanup and reference inspector. Two slots are an initial cap, **not verified maximum capacity**. Only 1–2 accepted by candidate configuration; future capacity changes require measured resource review. This is not a cross-worker/distributed scheduler.
- FIFO queue up to 8 waiting callers, 15 s maximum pre-browser wait. Exact account profile key conflict refuses rather than opening duplicate processes. Cancellation while queued wakes/reaps queue entry; no browser launches after it is cancelled. A slot is returned only after exiting context and Playwright driver, not merely when logical outcome becomes terminal.
- Pre-work capacity deferred maps explicitly to D8 DEFERRED, no external claim, no external work was started, existing W04 NOT_REACHED / existing read code with explanatory Korean text. No schema addition. A later authorized work is a new operation; never automatically re-dispatch a previously claimed/UNKNOWN write.
- Default BROWSER_RETAIN_IDLE_SECONDS=0: close remote process at operation end, preserve native auth profile only when consented. Without consent use ephemeral context; consent withdrawal/retirement still uses existing durable purge task plus sweeper. Existing profile cache is not exported and not logged. No change to platform policy or auth actor.
- Optional warm idle 1–120 s requires an independently justified login-session need (disabled by default), automatically expires, is evictable on contention, never interrupts active work or recovery. An active browser has max 30 minutes; expired work closes instead of indefinite detached retention. Existing context checks/guards and stale viewer URL invalidation preserved.
- Internal status metrics: browser_active counts occupied admission slots (incl startup/teardown), browser_capacity=2, browser_capacity_configured=1, browser_waiting, browser_admission_deferred (cumulative count since worker restart exposed as gauge), browser_peak_active. No account/work identifiers or payloads. Existing dashboard capacity/active panels remain compatible; new queue/deferred metrics available for subsequent dashboard tuning.
- Persistent session-cookie behavior is deliberately not guessed: native fixture shows ordinary persistent cookie survives process closure, session-only cookie does not. Fresh D8 is mandatory either way. Under default closure, some external platforms may require relogin, and Kmong renewal eligibility may be lost across work boundaries; live production equivalence cannot be claimed. If that is unacceptable, bounded warm retention may be considered explicitly after evaluating actual authorized platform behavior; no covert state sharing.

## Verification

Automated worker boundary, same-profile isolation, FIFO queue, queue overflow/timeout, cancellation, release on launch failure, admission telemetry, real local Chromium login, finish/close, persistent vs session-only profile behavior, and optional warm pressure eviction tested. W03 no-effect proof/replay invariants are unchanged; capacity deferral is before claim. Synthetic only. Separate integrated load fixture exercises actual Chromium rendered DOM read/form/commit/readback and queue resource measures; see the load-test report generated independently. No live AWS resource scaling or external platform CRUD has been evaluated against this candidate.

## Release gates and rollback

- Keep running release untouched. Test this candidate in isolated Docker profile/DB, validate persistent state survives only where expected, confirm no credential/cookie logs, verify exactly synchronous close where applicable, and repeat authenticated 4-platform service QA with authorized test account only if later approved. Review consent text if user expects a provider session-only cookie to remain indefinitely.
- Benchmark 1 and 2 contexts with workload including interactive login, longer active requests and same-profile conflicts; compare to CPU, RAM, PIDs and network indicators. Account for API concurrency separately. Do not use measured static/health load as evidence for browser-heavy maximum.
- On any crash/teardown uncertainty, do not reuse an UNKNOWN write; close/restart worker only after durable work settlement and existing release/recovery gates. The in-process lease cannot protect distributed scaling, a hung OS child not terminated by Playwright, or a process crash; container PID/memory fencing and independent process observation remain necessary.
- No provider auth bypass, no token copying, no session replay, no support changes for Mule/HipHopLE. Roll back by reverting candidate commit and ordinary validated release procedure; no data migrations.
