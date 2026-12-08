import json, sys
import psycopg
from psycopg.errors import CheckViolation
from psycopg.types.json import Jsonb

if len(sys.argv) != 2:
    raise SystemExit('usage: pg_four_core_probe.py <disposable PostgreSQL DSN>')
dsn = sys.argv[1]
conn = psycopg.connect(dsn, autocommit=True)
db = conn.execute('SELECT current_database()').fetchone()[0]
if not db.startswith('four_core_test_'):
    raise SystemExit('refusing database outside disposable test DB four_core_test_20261208')
account_id = conn.execute(
    "INSERT INTO accounts(identity_issuer,identity_subject) VALUES (%s,%s) RETURNING id",
    ('synthetic:local-validation', 'all-null-probe'),
).fetchone()[0]
empty_lesson_id = conn.execute(
    'INSERT INTO lessons(account_id) VALUES (%s) RETURNING id', (account_id,)
).fetchone()[0]
empty_copy_allowed = conn.execute(
    'SELECT draft_content IS NULL AND latest_content IS NULL AND applied IS NULL FROM lessons WHERE id=%s',
    (empty_lesson_id,),
).fetchone()[0]
conn.execute('DELETE FROM lessons WHERE id=%s', (empty_lesson_id,))
conn.execute(
    "ALTER TABLE lessons ADD CONSTRAINT lessons_minimum_one_copy "
    "CHECK (draft_content IS NOT NULL OR latest_content IS NOT NULL OR applied IS NOT NULL)"
)
all_null_rejected = False
try:
    conn.execute('INSERT INTO lessons(account_id) VALUES (%s)', (account_id,))
except CheckViolation:
    all_null_rejected = True
one_copy_id = conn.execute(
    'INSERT INTO lessons(account_id,applied) VALUES (%s,%s) RETURNING id',
    (account_id, Jsonb({'synthetic_binding': {}})),
).fetchone()[0]
one_copy_allowed = one_copy_id is not None
result = {
    'database': db,
    'candidate_all_null_lesson_accepted': empty_copy_allowed,
    'test_only_minimum_one_copy_check_rejects_all_null': all_null_rejected,
    'test_only_check_accepts_one_present_copy': one_copy_allowed,
    'scope': 'synthetic fixtures; test-only constraint added only to disposable database',
}
print(json.dumps(result, indent=2))
conn.close()
if not (empty_copy_allowed and all_null_rejected and one_copy_allowed):
    raise SystemExit(1)