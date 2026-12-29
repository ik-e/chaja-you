# Development deployment verification — 2026-12-29 11:59 KST

- Commit: acdf410cc1db2abccd405c3567b98e41eeef00bd
- Development branch: codex/r01-dev-deployment-20261228
- Image publication: [52433008908](https://github.com/ik-e/chaja-you/actions/runs/52433008908) — offline and publish_images success.
- Actual deployment: [52436818570](https://github.com/ik-e/chaja-you/actions/runs/52436818570) — offline and deploy_dev success; completed 2026-12-29 02:58:47 UTC.
- Observed external URL: https://drt2b3ypckvmm.cloudfront.net/
- Read-only smoke verification from a separate client:

| Path | HTTP status | Release evidence |
|---|---:|---|
| / | 200 | HTML contains exact expected SHA |
| /health | 200 | X-Deployment-Release matches exact SHA |
| /ready | 200 | X-Deployment-Release matches exact SHA, body code SUCCESS |
| /release.json | 200 | release_id equals exact SHA |

The prior README is a historical snapshot of the queued status at 11:41 KST; this addendum supersedes that deployment status only. The new commit is deployed. Authenticated user flows, new external platform writes, full-system load, and post-deployment monitoring metrics have not been verified in this smoke test. The local monitoring tunnel was inaccessible at the time of checking; this does not prove a monitoring outage.
