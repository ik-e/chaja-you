"""Persist safe synthetic Kmong readback evidence in the PostgreSQL work history."""

from uuid import UUID, uuid4

from psycopg.types.json import Jsonb

_SOURCE = {"kind": "MOCK", "environment": "MOCK", "revision": "kmong.service_listing.mock.v2"}
_FIELDS = (
    "evidence_id", "registration_id", "target", "kind", "method", "observed_at",
    "environment", "operation_id", "observed_state", "payload_digest", "asset_digests",
    "external_ref",
)
_TARGET_FIELDS = ("environment", "platform", "object_kind", "external_account_ref", "slot_ref")


class PgKmongObservationEvidence:
    def __init__(self, store, owner, work_id, goal_id):
        self._store = store
        self._owner = UUID(str(owner))
        self._work_id = UUID(str(work_id))
        self._goal_id = str(UUID(str(goal_id)))

    def record(self, request, readback):
        access = request["access"]
        correlation = {
            "access_id": str(UUID(access["access_id"])),
            "generation": access["generation"],
            "attempt_id": str(UUID(request["attempt_id"])),
        }
        if readback.verdict != "confirmed" or not readback.product_id or not readback.evidence:
            raise ValueError("expected confirmed product readback evidence")

        records = []
        for evidence in readback.evidence:
            record = {key: evidence[key] for key in _FIELDS if key in evidence}
            record["target"] = {key: evidence["target"][key] for key in _TARGET_FIELDS}
            records.append(record)
        facts = {
            "product_id": readback.product_id,
            "receipt_state": readback.goal_observation["observed_state"],
            "observed_title": readback.observed_title,
            "evidence": records,
        }
        record_id = uuid4()
        with self._store.transaction() as conn:
            self._store.require_owner(conn, self._owner)
            row = conn.execute(
                "SELECT current_state FROM works WHERE owner_id=%s AND work_id=%s",
                (self._owner, self._work_id),
            ).fetchone()
            goal = row["current_state"].get(self._goal_id, {}) if row is not None else {}
            if (goal.get("claim_id") != correlation["attempt_id"]
                    or goal.get("access") != dict(access) or goal.get("phase") != "VERIFYING"):
                raise PermissionError("observation does not match the current work attempt")
            conn.execute(
                "INSERT INTO history(record_id,scope_kind,owner_ref,record_kind,source,scope,"
                "correlation,facts,retention_class,retention_policy_ref)"
                " VALUES (%s,'OWNER',%s,'OBSERVATION',%s,%s,%s,%s,'WORK_EVIDENCE','R03-MOCK-WORK-EVIDENCE')",
                (record_id, self._owner, Jsonb(_SOURCE),
                 Jsonb({"work_id": str(self._work_id), "goal_id": self._goal_id}),
                 Jsonb(correlation), Jsonb(facts)),
            )
        return str(record_id)

    def read(self, record_id):
        with self._store.transaction() as conn:
            self._store.require_owner(conn, self._owner)
            row = conn.execute(
                "SELECT correlation,facts FROM history WHERE record_id=%s AND scope_kind='OWNER'"
                " AND owner_ref=%s AND record_kind='OBSERVATION' AND source=%s"
                " AND scope->>'work_id'=%s AND scope->>'goal_id'=%s",
                (UUID(str(record_id)), self._owner, Jsonb(_SOURCE), str(self._work_id), self._goal_id),
            ).fetchone()
        return dict(row) if row is not None else None
