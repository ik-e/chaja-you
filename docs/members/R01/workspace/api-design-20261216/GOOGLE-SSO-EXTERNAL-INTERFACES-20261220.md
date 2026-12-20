# Google SSO 외부 연동 목록 — 2026-12-20
TASK-071. AUTH-API-LIST-20261220.md 보완. 목록 단계 결정이며 구현 검증이나 OpenAPI freeze 아님.

공식 근거 (2026-12-20 확인):
- https://developers.google.com/identity/gsi/web/guides/get-google-api-clientid
- https://developers.google.com/identity/gsi/web/reference/html-reference
- https://developers.google.com/identity/gsi/web/guides/verify-google-id-token

## 사전 설정
Web OAuth client, Client ID, Authorized JavaScript origins, 정확한 HTTPS login URI, Branding(홈페이지/개인정보처리방침/지원 연락처/허용 도메인), Audience 및 게시/검증 조건. 기본 openid/email/profile 범위로 충분. SDK는 Google 원본에서 로드. CSP 사용 시 GIS script/frame/connect/style 허용 조건, COOP 및 Referrer-Policy 검토. 실제 도메인과 Cloud 등록 미확인.

## 연동 목록
| ID | 방향 | Method / interface | 대상 | 입력 / 결과 |
|---|---|---|---|---|
| G-EXT-01 | UI → Google | GET | https://accounts.google.com/gsi/client | SDK script |
| G-EXT-02 | UI → GIS | HTML API | g_id_onload, g_id_signin | data-client_id, data-login_uri, data-ux_mode=redirect, data-auto_prompt=false; 사용자 로그인 버튼 |
| Q01 | GIS/browser → service | POST | /auth/google | credential ID token, g_csrf_token body/cookie, optional client_id |
| G-EXT-03 | server → Google | GET | https://www.googleapis.com/oauth2/v1/certs (PEM) or https://www.googleapis.com/oauth2/v3/certs (JWK) | public signing keys; cache according to Cache-Control; library-selected endpoint |

G-EXT-02 is SDK interface, not independent REST endpoint. Google internal authentication endpoints are SDK-managed; do not invent or pin undocumented requests. Python google-auth verify_oauth2_token with configured audience recommended; actual endpoint selected by library, cache transport and timeout verified during implementation. No production tokeninfo calls; no authorization-code exchange, userinfo, refresh or revoke endpoint in this design.

Q01: verify matching nonempty CSRF cookie/body first, then signature/aud/iss/exp and nonempty sub. Optional nonce if adopted requires issuance and replay protection. Do not trust client_id body as audience authority. Use sub as account key; profile claims optional. Do not log/store raw credential. Issue own authentication only after active account confirmed. Redirect UX success should navigate to fixed same-origin service page (303 candidate); error navigation/content type tested later. Q02 GET /account and Q16 DELETE /account remain; Q03 excluded per list decision.

## verification boundary
Official docs support direct POST and key verification; list covers setup, SDK, callback, keys, own auth and account lifecycle. Actual GIS/browser integration, Google Cloud configuration, cookie behavior, nonce/TTL, account recovery and retirement, V16 synchronization pending. No new public API or DB table. External platform browser authentication is separate.
