# Local Docker document-only recheck (2026-12-30 12:02 KST)

User explicitly requested local Docker document access only, not login. Existing chajayou-local-c8cc78d0-browser-worker-1 (local worker image cdbb41b8f7ec); actual application settings_from_env + ephemeral_opener, headless True, locale ko-KR, upstream proxy not configured (existing local config), existing Docker egress network untouched. Fresh isolated browser context per platform, no account profile/cookies, initial exact GET document only (same-host normal redirects observed); subresources/other routes aborted, closed immediately after response commit. One navigation per platform; no credentials, login, write, retry or network/identity changes. This is diagnostic document access, not full UI/login/CRUD QA.

| Platform same entry route | Earlier ordinary local Edge | Local Docker now | AWS 11:52–53 |
|---|---|---|---|
| HipHopPlayYa advertise | 200 | one GET 200, 767ms (includes browser setup) | GET 429 |
| HipHopLE lesson category | 200 | GET 307 at 625ms → redirect GET 403 at 790ms (includes browser setup) | GET 307→403 |

No local or AWS requests beyond those described. HipHopPlayYa difference remains correlated with deployment/network/browser context. HipHopLE reproduced access rejection in local Docker without AWS; AWS deployment alone is not necessary for that failure. Browser/environment/session/redirect policy may matter; exact provider rule and public outbound IP equivalence are not established, no IP-only inference. No follow-up request after 403. The program stopped successfully, both ephemeral contexts closed.
