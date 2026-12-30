# Kmong natural authentication renewal: actual DevCell01, 2026-12-30

User authorized dev deployment and natural refresh QA. Release e0de0c13, worker started 02:01:51Z unchanged. At 11:06 direct user login yielded W02 request1824 confirmed list11; original short cookie expiry 12:06:35–36 KST (only cookie expiry metadata, no credential values). No additional Kmong operation between then and natural expiry. SSM 6978a3da-7187-4693-bf5c-0d36bc6d39ad verified current worker and latest W02 1824, unfinished0. SSM aca9849a-72bd-438a-aca4-eb889175aabc at 12:10 verified exact same owner profile, 10 cookie rows, two past natural expiration timestamps. Both development paired flags true. No TTL/profile changes.

At 12:11 one manual app lookup (W02 request1916, submitted at 03:11:21Z), no user platform login:
- GET /my-gigs 307 at181ms, guard allowed.
- browser emitted POST kid.kmong.com/api/authentication/v1/refresh, mediated explicit verified proxy fetch observed direct request ID484a7653470a453db596, HTTP202 at202ms; browser guard allowed and fulfilled 202 at213ms (browser logical event + direct wire observation are one mediated refresh, not two independent invocations).
- subsequent GET /my-gigs 200 (231ms), then 200 (192ms).
- goal1919 END1920 SUCCESS confirmed 11 items; work1918 END1921 SUCCESS confirmed at03:11:28Z, 7.38s whole work. UI fresh 12:11 listing 11, no login popup. Unfinished work0.
- Exact profile post-check 12:12: 10 rows; two short expiry timestamps advanced to 13:11:22–23 KST, long-lived retention unchanged except ordinary refreshed cookie metadata. SSM 16dd4a48-f070-425f-975e-721de92a79e9. 83 HTTP trace events, 28 unique logical event IDs across all observed request types; mediated events overlap, not raw wire count.

PASS for one real naturally expired access-session refresh, no new login, new authenticated list, work terminal and new expiration metadata. Not evidence of indefinite or 30-day validity. No external writes or forced expiry. #1015219 test listing not deleted; explicit action-time approval pending. No further requests for HipHopPlayYa/LE.
