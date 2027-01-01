# Development-only local laptop demo (transport + synthetic fixture)

This is NOT a supported external platform integration, AWS egress proxy, or a
production feature. The mock browser has six named independent synthetic
records with basic title CRUD; it is NOT the product W01/W02/W03 mapped
workflow and does not represent any real site's complete reference schema.
The supported/unsupported production platform flags remain unchanged.

## Enable only in a separately approved development release

Default: disabled. The existing DevCell01 config loader accepts an optional
paired JSON configuration:
- CHAJAYOU_DEV_LOCAL_DEMO_ENABLED: true (JSON boolean)
- CHAJAYOU_DEV_LOCAL_DEMO_OWNER_ID: exact positive integer for the approved
  demonstration account (do not commit the real account identifier).

When disabled, use false and null or omit both. Only the API receives these
settings, not the remote browser worker. Exact single trusted CloudFront
development origin, owner authentication, existing CSRF gate and client
release fence apply. No production checkbox, no public API schema entry.
Keep single API process; this temporary in-memory demonstration state is
not suitable for multi-instance scheduling or persistent application records.

## Use (after independent actual development AWS validation)

1. Sign in as the approved owner and open /viewer/local-demo/control.
   Prepare a pairing; open its viewer only after the laptop has connected.
2. On the laptop use a separate Python 3.12 environment with the project's
   pinned Playwright and websockets packages, and installed Google Chrome.
   Run: python tools/local_demo_runner.py --origin <exact development HTTPS origin> --session <demo id>
   Enter the one-time pairing code at the hidden prompt, never in shell args.
3. Open the viewer and interact only with the synthetic fixture. Explicit
   simulation warning is always visible. Do not type real credentials.
4. Use the control page's revoke button, or close the runner. The pairing
   expires after 120 seconds; session expires after 600 seconds. After device
   disconnect, a fresh pairing is required; a viewer reconnection requires a
   new single-use permit. Restart invalidates everything.

The laptop initiates outbound authenticated WSS; no incoming listener,
arbitrary destination, general command execution, network forwarding, cookie
transfer, external site navigation or automatic fallback on external block.
Screen frames and input are not stored/logged. All state is ephemeral. No
external effects or Operations writes occur. Actual AWS deployment, exact
CloudFront forwarding and full integrated common W01/W02/W03 fixture routing
remain separate validation steps.

## Verification

- Backend test_local_demo_relay: ownership, origin, paired configuration,
  one-time token, reconnect generations, invalid commands/frame, logout/revoke.
- test_local_demo_fixture: six independent synthetic CRUD state transitions in
  real Chromium; no external network requests.
- Runtime configuration tests: missing settings off, paired owner validation,
  API-only projection and existing configuration compatibility.
- Local wire PoC: two real Chrome processes and actual product relay/runner,
  HTTPS/WSS loopback; control pair, visible synthetic result, fresh reconnection
  and revoke all passed. No real AWS or external platform calls.
