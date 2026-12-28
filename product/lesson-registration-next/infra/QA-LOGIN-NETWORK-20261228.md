# Six-platform login network audit (2026-12-28 KST)

Scope: ordinary user-performed login, network request metadata only. No credentials, cookies, headers, payloads, tokens, raw HAR, query identifiers, or external writes retained. CONNECT checks from actual AWS browser worker via egress proxy; GET probes without credentials are not equivalent to browser login. No allowance for telemetry/advertising or bypass of third-party access protection.

| Platform | Direct browser evidence | AWS CONNECT | Anonymous HTTP probe (AWS) | Assessment |
|---|---|---|---|---|
| Kmong | POST https://kid.kmong.com/api/authentication/v1/email 200; subsequent logged-in UI; POST analytics-app.kmong.com/user/v1/session 200 is analytics, not authenticated dependency | kid.kmong.com 403; kmong.com 200; analytics-app.kmong.com 403 | home 200 | Proven missing authentication host; scope exact host to login only, both worker and proxy |
| Soomgo | POST https://api.soomgo.com/api2/auth/login 200; POST /api2/auth/web-token 201; POST /v1/accounts/web-socket/token 201; redirect received-requests | soomgo.com, api.soomgo.com both 200; api.soomgoexp.com 403 (not observed auth submit) | login URL 403 | Actual auth host already permitted; investigate live browser path separately, no speculative allowlisting |
| Prompie | POST https://prompie.com/accounts/passkeys/api/authentication/begin/ 200; POST https://prompie.com/accounts/login/ 302; authenticated received-requests UI | prompie.com 200 | login page 200 | Direct login verified; no missing auth host |
| HipHopPlaya | POST https://hiphopplaya.com/g2/bbs/login_check.php 200; redirected to authenticated home; same-origin notification POST 200 | hiphopplaya.com 200 | login page 429 | Direct login host allowed, HTTP rate limit on AWS probe, not proxy denial |
| HipHopLE | POST https://hiphople.com/ 302; authenticated market UI; anonymous local GET 403 | hiphople.com 200 | market 403 | Actual auth host allowed; origin restriction distinct from CONNECT |
| Mule | POST https://www.mule.co.kr/auth/login_security 302; POST /auth/loginGuard 200; POST /api/checkActiveUser 200; authenticated home; anonymous local GET 403, challenge hostname observed | www.mule.co.kr 200; challenges.cloudflare.com 403 | lesson page 403 | Actual auth host allowed; origin access/challenge restriction; do not bypass |

Evidence: AWS SSM CONNECT command 042f6628-923a-4212-bad2-9ce0ad682e4b; public GET 7f999304-3f23-4b97-b5e3-868b13a9e588. Anonymous browser metadata: six-platform-anonymous-network.json. Current live release 4723a8f3; exact login host source fix tested locally (95 backend, 6 runtime config, 9 cell runtime tests passing). Not deployed.





## Deployed QA observations (16:31 KST)

Database evidence from W02 EXTERNAL_GOAL terminal results since 15:30 KST; platform IDs joined against the actual stored platform origin. All listed tasks have a terminal result. Successful authenticated observations are Prompie #170 and #317, Soomgo #202. Later Soomgo #329 and #371 returned auth_required. No confirmed result was recorded in this interval for Kmong, Mule, HipHopPlaya, HipHopLE. Failures include auth_required, blocked, and unknown. These are not the same observations as the successful direct Edge logins above.

Exact implementation: dfd60fd0 introduces platform-specific interactive login_hosts in read_roles, ReadProfile, remote-viewer guard, worker account network scope and infrastructure egress manifest. kid.kmong.com is not added to normal write authority or normal platform read hosts. Previous c948e248 includes lost display-tab recovery, unauthenticated-session reclaim and container PID monitoring/limit. Runtime config must be updated in lockstep with the release. No wildcard or third-party protection bypass. Repeat W02 through deployed UI after rollout; distinguish accepted, actual login and confirmed listing result.
