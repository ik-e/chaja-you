# R01 closeout — 2026-12-02
Baseline RB-20261202-01 (8d9c667); parent 295a4daf83f54f91bb1fbe8cb1e1955f22e0f310.
Status: REPAIR_CANDIDATE / official validation and direct team ACK pending.
Nine unique findings addressed: R01-004 STATUS prior_query_ref, 005 GoalCounts, 006 partial admission, 007 zero not completion, 008 exact nonblank keys, 009 single environment (ACTUAL default), 010 initial ACCEPTED projection, R05 IF-05 READ dispatch only, IF-06 blocked auth unusable. IF-08 duplicates 004. No new tables or routes. Existing HOLD and lifecycle policies retained.
R02/R03 reported baseline 39 regressions passing; product transition OG-D1~4 remains: immutable receipt vs current draft, latest commit vs discard, exact target/field evidence, logical retirement vs disposal. R04 direct response and IF-01~08 direct ACK pending. No main/product change.
Reconstructed candidate includes 152 regression fixtures; previous transient 174/174 check does not establish this exact commit passed. Official validate-v03.py, extra READ dispatch/partial admission fixtures, schema/dictionary/DDL semantic review and actual gateway/PG/HTTP/browser/provider tests pending. No release authorization. Exact Unicode key transport and migration, filtered accepted_at and cursor scope require gateway verification.

## Follow-up verification
Added six IF05/partial admission regression fixtures. Focused JS subset evaluator: 158/158 expected results, 867 local references resolved, 40 routes, 9 tables/97 fields. Not full Draft 2020-12 or format validation. Official Python execution blocked by container GitHub DNS; direct ACK and actual integration remain pending. Filtered admission requires gateway verification.
