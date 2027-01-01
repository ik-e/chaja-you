"""Read-only business observability projections, executed inside the API container.

Never output account IDs, target URLs, durations of individual jobs, or raw records.
A missing END is unresolved, not an external failure or success.
The window is a cohort of accepted REQUESTs, not a count of duplicate attempts.
"""
from __future__ import annotations

import os
import sys
import time


WINDOWS = {"24h": 24, "7d": 168}
OPERATIONS = {"READ", "CREATE", "UPDATE", "DELETE", "IMPORT"}
OUTCOMES = {"SUCCESS", "FAILED", "UNKNOWN", "UNRESOLVED", "INTEGRITY_ERROR"}
EFFECTS = {
    "confirmed", "failed", "not_reached", "unknown", "partial", "not_found",
    "blocked", "auth_required", "unresolved", "integrity_error",
}
BASE = """
WITH accepted AS MATERIALIZED (
 SELECT r.id,r.account_id,r.version,r.created_at,r.data->>'operation' AS operation,
        CASE WHEN jsonb_typeof(r.data->'targets')='array' THEN r.data->'targets' ELSE '[]'::jsonb END AS targets
 FROM chajayou.operations r
 JOIN chajayou.operations p ON p.type='RESPONSE' AND p.record_refs[1]=r.id
   AND p.account_id=r.account_id AND p.version=r.version
 WHERE r.type='REQUEST' AND r.action IN ('W02','W03','I01')
   AND r.created_at >= now()-(%s * interval '1 hour')
   AND p.data->'http_status'='202'::jsonb AND p.data#>'{result,accepted}'='true'::jsonb
   AND p.data#>'{result,work_id}'=to_jsonb(r.id)
   AND ((r.action='W02' AND r.data->>'operation'='READ')
      OR (r.action='I01' AND r.data->>'operation'='IMPORT')
      OR (r.action='W03' AND r.data->>'operation' IN ('CREATE','UPDATE','DELETE')))
),
goals AS MATERIALIZED (
 SELECT a.id,a.account_id,a.version,a.operation,t.target,t.idx-1 AS goal_index,
        CASE WHEN t.target->>'platform_id' IN ('1','2','3','4','5','6','7','8')
             THEN t.target->>'platform_id' ELSE 'other' END AS platform
 FROM accepted a CROSS JOIN LATERAL jsonb_array_elements(a.targets) WITH ORDINALITY AS t(target,idx)
),
goal_facts AS (
 SELECT g.id,g.operation,g.platform,g.goal_index,count(t.id) AS tasks,
        count(e.id) AS ends,
        bool_and(t.account_id=g.account_id AND t.version=g.version
           AND t.data->>'operation'=g.operation AND t.data->'target'=g.target
           AND (e.id IS NULL OR (e.account_id=g.account_id AND e.version=g.version
             AND e.data#>'{result,goal_index}'=to_jsonb(g.goal_index)
             AND e.data#>'{result,result,platform_id}'=g.target->'platform_id'))) AS identity_ok,
        max(e.data->>'outcome') AS outcome,
        max(CASE WHEN g.operation='READ' THEN e.data#>>'{result,read_status}'
                 WHEN g.operation='IMPORT' THEN e.data#>>'{result,result,result}'
                 ELSE e.data#>>'{result,result,external_effect}' END) AS effect
 FROM goals g
 LEFT JOIN chajayou.operations t ON t.type='TASK' AND t.action='EXTERNAL_GOAL'
   AND t.record_refs[1]=g.id AND t.data->>'goal_index'=g.goal_index::text
 LEFT JOIN chajayou.operations e ON e.type='END' AND e.record_refs[1]=t.id
 GROUP BY g.id,g.operation,g.platform,g.goal_index
),
classified AS (
 SELECT operation,platform,
  CASE WHEN tasks=0 THEN 'UNRESOLVED'
       WHEN tasks<>1 OR identity_ok IS NOT TRUE OR ends>1 THEN 'INTEGRITY_ERROR'
       WHEN ends=0 THEN 'UNRESOLVED'
       WHEN outcome NOT IN ('SUCCESS','FAILED','UNKNOWN') OR effect IS NULL THEN 'INTEGRITY_ERROR'
       WHEN (operation='READ' AND effect NOT IN ('confirmed','not_found','partial','unknown','blocked','auth_required'))
          OR (operation='IMPORT' AND effect NOT IN ('confirmed','not_reached','failed','unknown'))
          OR (operation IN ('CREATE','UPDATE','DELETE') AND effect NOT IN ('confirmed','not_reached','failed','unknown'))
       THEN 'INTEGRITY_ERROR' ELSE outcome END AS outcome,
  CASE WHEN tasks=0 THEN 'unresolved'
       WHEN tasks<>1 OR identity_ok IS NOT TRUE OR ends>1 THEN 'integrity_error'
       WHEN ends=0 THEN 'unresolved'
       WHEN (operation='READ' AND effect IN ('confirmed','not_found','partial','unknown','blocked','auth_required'))
          OR (operation='IMPORT' AND effect IN ('confirmed','not_reached','failed','unknown'))
          OR (operation IN ('CREATE','UPDATE','DELETE') AND effect IN ('confirmed','not_reached','failed','unknown'))
       THEN effect ELSE 'integrity_error' END AS effect
 FROM goal_facts
)
"""
GOAL_SQL = BASE + """
SELECT operation,platform,outcome,effect,count(*) FROM classified
GROUP BY operation,platform,outcome,effect ORDER BY 1,2,3,4
"""
WORK_SQL = BASE + """
, representative AS (
 SELECT a.id,a.created_at,count(t.id) tasks,count(e.id) ends,
   bool_and(t.account_id=a.account_id AND t.version=a.version AND t.data->>'operation'=a.operation
     AND (e.id IS NULL OR (e.account_id=a.account_id AND e.version=a.version
           AND e.data#>>'{result,operation}'=a.operation))) AS identity_ok,
   max(e.data->>'outcome') outcome,max(e.created_at) ended_at
 FROM accepted a LEFT JOIN chajayou.operations t ON t.type='TASK' AND t.action='EXTERNAL_WORK'
 AND t.record_refs[1]=a.id LEFT JOIN chajayou.operations e ON e.type='END' AND e.record_refs[1]=t.id
 GROUP BY a.id,a.created_at
), status AS (
 SELECT CASE WHEN tasks<>1 OR identity_ok IS NOT TRUE OR ends>1 THEN 'INTEGRITY_ERROR'
          WHEN ends=0 THEN 'UNRESOLVED'
          WHEN outcome IN ('SUCCESS','FAILED','UNKNOWN') AND ended_at>=created_at THEN outcome
          ELSE 'INTEGRITY_ERROR' END AS outcome,
        extract(epoch from ended_at-created_at) AS elapsed
 FROM representative
)
SELECT outcome,count(*),percentile_cont(0.5) within group(order by elapsed),
 percentile_cont(0.95) within group(order by elapsed)
FROM status GROUP BY outcome ORDER BY outcome
"""
COUNTS_SQL = """
SELECT count(DISTINCT r.account_id) FILTER (WHERE r.action IN ('L01','L04','L05','L06','L07','W01','W02','W03','I01')),
 count(*) FILTER (WHERE r.action='L01' AND p.data#>>'{result,mutation}'='confirmed')
FROM chajayou.operations r JOIN chajayou.operations p ON p.type='RESPONSE' AND p.record_refs[1]=r.id
 AND p.account_id=r.account_id AND p.version=r.version
WHERE r.type='REQUEST' AND r.account_id IS NOT NULL
 AND r.created_at>=now()-(%s * interval '1 hour')
 AND p.data->>'http_status' IN ('200','201','202','204')
"""
QUANTILE_SQL = BASE + """
, unique_work_tasks AS MATERIALIZED (
 SELECT t.record_refs[1] AS request_id
 FROM chajayou.operations t
 JOIN (SELECT DISTINCT id FROM accepted) a ON a.id=t.record_refs[1]
 WHERE t.type='TASK' AND t.action='EXTERNAL_WORK'
 GROUP BY t.record_refs[1]
 HAVING count(*)=1
), ended AS (
 SELECT extract(epoch from e.created_at-a.created_at) AS elapsed
 FROM accepted a JOIN unique_work_tasks u ON u.request_id=a.id
 JOIN chajayou.operations t ON t.type='TASK' AND t.action='EXTERNAL_WORK'
 AND t.record_refs[1]=a.id AND t.account_id=a.account_id AND t.version=a.version
 AND t.data->>'operation'=a.operation
 JOIN chajayou.operations e ON e.type='END' AND e.record_refs[1]=t.id
 AND e.account_id=a.account_id AND e.version=a.version AND e.created_at>=a.created_at
 AND e.data->>'outcome' IN ('SUCCESS','FAILED','UNKNOWN')
 AND e.data#>>'{result,operation}'=a.operation
)
SELECT count(*),percentile_cont(0.5) within group(order by elapsed),
 percentile_cont(0.95) within group(order by elapsed) FROM ended
"""


EVENT_SQL = """
SELECT t.action,
 CASE WHEN t.action='CLEANUP_RESOURCES' AND t.data->>'reason' IN
 ('consent_withdrawn','account_retired','retention_expired') THEN t.data->>'reason' ELSE 'other' END AS reason,
 CASE WHEN e.id IS NULL THEN 'UNRESOLVED'
      WHEN e.account_id IS DISTINCT FROM t.account_id OR e.version<>t.version THEN 'INTEGRITY_ERROR'
      WHEN e.data->>'outcome' IN ('SUCCESS','FAILED','UNKNOWN') THEN e.data->>'outcome'
      ELSE 'INTEGRITY_ERROR' END AS outcome,
 count(*)
FROM chajayou.operations t LEFT JOIN chajayou.operations e
 ON e.type='END' AND e.record_refs[1]=t.id
WHERE t.type='TASK' AND t.action IN
 ('OBSERVE_REFERENCE','REFERENCE_RUN','RESTORE_REFERENCE','REFERENCE_INCIDENT',
 'CLEANUP_RESOURCES','RECORD_CONSENT','CREATE_AUTH_PROFILE','RECORD_AUTH_EVIDENCE','RECONCILE_APPLIED_DELETE','RECOVER_STRUCTURE')
 AND t.created_at>=now()-(%s * interval '1 hour')
GROUP BY 1,2,3 ORDER BY 1,2,3
"""
EVENT_ACTIONS = {
    "OBSERVE_REFERENCE","REFERENCE_RUN","RESTORE_REFERENCE","REFERENCE_INCIDENT",
    "CLEANUP_RESOURCES","RECORD_CONSENT","CREATE_AUTH_PROFILE","RECORD_AUTH_EVIDENCE",
    "RECONCILE_APPLIED_DELETE","RECOVER_STRUCTURE",
}
RETRY_SQL = BASE + """
SELECT a.operation, count(DISTINCT (t.record_refs[1],t.data->>'goal_index'))
FROM accepted a JOIN chajayou.operations t ON t.type='TASK'
 AND t.action IN ('CREATE_EXTERNAL','UPDATE_EXTERNAL','DELETE_EXTERNAL')
 AND t.account_id=a.account_id AND t.version=a.version
 AND t.data->'execution_claim'='true'::jsonb AND t.data->'attempt_no'='2'::jsonb
 AND t.record_refs[1]=a.id
WHERE a.operation IN ('CREATE','UPDATE','DELETE')
GROUP BY a.operation ORDER BY a.operation
"""

def metric(name: str, value: int | float, **labels: str) -> str:
    # No caller-supplied field can become a label other than bounded enums below.
    suffix = "{" + ",".join(f'{k}="{v}"' for k, v in labels.items()) + "}" if labels else ""
    return f"{name}{suffix} {value}"


def report(cursor) -> list[str]:
    out = []
    for window, hours in WINDOWS.items():
        cursor.execute(COUNTS_SQL, (hours,))
        accounts, created = cursor.fetchone()
        out.extend([metric("chaja_ops_cohort_accounts", accounts, window=window),
                    metric("chaja_ops_cohort_created_lessons", created, window=window)])
        outcome_counts = {}
        effect_counts = {}
        accepted_counts = {}
        cursor.execute(GOAL_SQL, (hours,))
        for op, platform, outcome, effect, count in cursor.fetchall():
            if op not in OPERATIONS or platform not in {"1","2","3","4","5","6","7","8","other"} or outcome not in OUTCOMES or effect not in EFFECTS:
                raise ValueError("invalid aggregate")
            key = op, platform
            accepted_counts[key] = accepted_counts.get(key, 0) + count
            outcome_counts[key + (outcome,)] = outcome_counts.get(key + (outcome,), 0) + count
            effect_counts[key + (effect,)] = effect_counts.get(key + (effect,), 0) + count
        for (op, platform), count in sorted(accepted_counts.items()):
            labs = dict(window=window, operation=op, platform=platform)
            out.append(metric("chaja_ops_cohort_accepted_goals", count, **labs))
            for outcome in sorted(OUTCOMES):
                out.append(metric("chaja_ops_cohort_goal_outcomes", outcome_counts.get((op,platform,outcome), 0), **labs, outcome=outcome))
            for effect in sorted(EFFECTS):
                out.append(metric("chaja_ops_cohort_effects", effect_counts.get((op,platform,effect), 0), **labs, effect=effect))
        cursor.execute(WORK_SQL, (hours,))
        work = {}
        for outcome, count, _, _ in cursor.fetchall():
            if outcome not in OUTCOMES:
                raise ValueError("invalid representative outcome")
            work[outcome] = count
        out.append(metric("chaja_ops_cohort_accepted_work", sum(work.values()), window=window))
        for outcome in sorted(OUTCOMES):
            out.append(metric("chaja_ops_cohort_work_outcomes", work.get(outcome, 0), window=window, outcome=outcome))
        cursor.execute(EVENT_SQL, (hours,))
        for action, reason, outcome, count in cursor.fetchall():
            if action not in EVENT_ACTIONS or reason not in {"consent_withdrawn","account_retired","retention_expired","other"} or outcome not in OUTCOMES:
                raise ValueError("invalid security/incident aggregate")
            out.append(metric("chaja_ops_cohort_system_tasks", count, window=window, action=action, reason=reason, outcome=outcome))
        cursor.execute(RETRY_SQL, (hours,))
        for operation, count in cursor.fetchall():
            if operation not in {"CREATE","UPDATE","DELETE"}:
                raise ValueError("invalid retry aggregate")
            out.append(metric("chaja_ops_cohort_second_attempt_goals", count, window=window, operation=operation))
        cursor.execute(QUANTILE_SQL, (hours,))
        measured, p50, p95 = cursor.fetchone()
        out.append(metric("chaja_ops_cohort_duration_measured", measured, window=window))
        for quantile, duration in (("0.5",p50),("0.95",p95)):
            if duration is not None:
                out.append(metric("chaja_ops_cohort_duration_seconds", duration, window=window, quantile=quantile))
    return out


def main() -> int:
    try:
        # The query runs inside the backend container; offline projection tests need no DB driver.
        import psycopg

        with psycopg.connect(
            os.environ["DB_DSN"], sslmode="verify-full",
            sslrootcert="/etc/ssl/certs/rds-global-bundle.pem",
            connect_timeout=4,
        ) as conn:
            with conn.cursor() as cursor:
                cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                cursor.execute("SET LOCAL statement_timeout = '2s'")
                cursor.execute("SET LOCAL lock_timeout = '500ms'")
                result = report(cursor)
        print("chaja_ops_report_up 1")
        print(metric("chaja_ops_report_timestamp_seconds", int(time.time())))
        print("\n".join(result))
        return 0
    except Exception:
        # A failure removes the old aggregate file; no mistaken zero or stale success.
        print("chaja_ops_report_up 0")
        return 1


if __name__ == "__main__":
    sys.exit(main())
