"""Two things R03 does for R05's modules through ``host``, each bound to one exact attempt.

  read_approved_asset(access_id, generation, attempt_id, asset_id) -> bytes
      The approved image content for a goal that is being executed. R03 checks that the attempt belongs to that
      access and generation, that the access may still send a write effect (the same check as permit_check), that
      the asset is one of the main images the instructor approved, and that the bytes match the approved digest
      and size. Where the bytes come from is the asset source (MOCK: a folder of synthetic files named by asset id).
  record_observation(access_id, generation, attempt_id, observation) -> record_id
      Stores what a read-only observation saw as an OBSERVATION history record of the work, tied to the attempt, and
      returns its id. R05 puts that id in ``evidence_refs``. Only a goal in VERIFYING for that exact attempt accepts it.
      ``observation`` = {"source_revision": str, "facts": {...raw, never shown}, "fact": {"field_key", "path", "value"}}.
      The contract makes an OBSERVATION history item carry ``query_ref`` and one ObservationFact, so ``fact`` (the one
      fact the item shows, PRESENT) is required; R03 completes it (applicability, qualified, evidence = this record,
      time, source) and refuses a field key or value the contract does not allow.
  read_observation(access_id, generation, record_id) -> the stored observation payload
      Re-reads a record for the same access and generation.

Every failure to match an attempt looks the same (AUTH_REQUIRED, no reason) and changes nothing.
"""
import hashlib
import json
import re
from pathlib import Path
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb

from ..errors import AppError
from .pg_works import write_history

_ASSET_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_MAX_ASSET_BYTES = 10 * 1024 * 1024
_MAX_OBSERVATION_BYTES = 64 * 1024
_POINTER = re.compile(r"^(?:/(?:[^~/]|~[01])*)*$")
_FACT_VALUES = {  # the ObservationFact keys R05's Kmong readback reports and the value each allows (exchange-v03)
    "obs.submission": lambda v: v in ("NOT_SUBMITTED", "SUBMITTED", "WITHDRAWN"),
    "obs.title": lambda v: isinstance(v, str) and v != "",
    "obs.native_id": lambda v: isinstance(v, str) and v != ""}


def _denied():
    return AppError("AUTH_REQUIRED", "확인에 실패했습니다.")


class MockAssetSource:
    """Synthetic files in one folder, named exactly by asset id. Nothing outside the folder can be read."""

    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        if not self.folder.is_dir():
            raise ValueError("the mock asset folder does not exist")

    def read(self, asset_id):
        if not isinstance(asset_id, str) or not _ASSET_ID.fullmatch(asset_id):
            raise ValueError("unsafe asset id")
        path = (self.folder / asset_id).resolve()
        if path.parent != self.folder or not path.is_file() or path.stat().st_size > _MAX_ASSET_BYTES:
            raise FileNotFoundError("no such approved file")
        return path.read_bytes()


class PgHost:
    def __init__(self, store, auth, asset_source=None):
        self.store, self.auth, self.asset_source = store, auth, asset_source

    # ---- locating the exact attempt ----------------------------------------
    @staticmethod
    def _ids(access_id, generation, attempt_id):
        try:
            if isinstance(generation, bool) or not isinstance(generation, int) or generation < 1:
                raise ValueError
            return str(UUID(str(access_id))), generation, str(UUID(str(attempt_id)))
        except (ValueError, TypeError, AttributeError):
            raise _denied() from None

    def _find(self, conn, access_id, generation, attempt_id, phase, lock=False):
        rows = conn.execute(
            "SELECT w.owner_id, w.work_id, g.key AS goal_id, g.value AS goal, w.accepted_inputs "
            "FROM works w CROSS JOIN LATERAL jsonb_each(w.current_state) AS g(key, value) "
            "WHERE g.value->>'claim_id' = %s AND g.value->'access'->>'access_id' = %s "
            "AND g.value->'access'->>'generation' = %s AND g.value->>'phase' = %s", (
                attempt_id, access_id, str(generation), phase)).fetchall()
        if len(rows) != 1:
            raise _denied()
        found = rows[0]
        try:
            self.store.require_owner(conn, found["owner_id"])  # accounts first, as everywhere
        except AppError:
            raise _denied() from None
        if lock:  # re-read under the work lock: the goal may have moved on since the first look
            again = conn.execute("SELECT current_state FROM works WHERE owner_id=%s AND work_id=%s FOR UPDATE",
                                 (found["owner_id"], found["work_id"])).fetchone()
            goal = again["current_state"].get(found["goal_id"], {})
            if goal.get("phase") != phase or goal.get("claim_id") != attempt_id:
                raise _denied()
        return found

    # ---- approved image content ---------------------------------------------
    def read_approved_asset(self, access_id, generation, attempt_id, asset_id):
        access_id, generation, attempt_id = self._ids(access_id, generation, attempt_id)
        with self.store.transaction() as conn:
            found = self._find(conn, access_id, generation, attempt_id, "EXECUTING")
        frozen = (found["accepted_inputs"] or {}).get(found["goal_id"]) or {}
        images = (frozen.get("prepared_values") or {}).get("main_images")
        ref = next((r for r in images or [] if isinstance(r, dict) and r.get("asset_id") == asset_id), None)
        if ref is None or not isinstance(asset_id, str):
            raise AppError("PERMISSION_DENIED", "승인된 자료가 아닙니다.")
        self.auth.verify_permit(found["owner_id"], access_id, generation, effect=True)  # revoked access reads nothing
        if self.asset_source is None:
            raise AppError("RUNTIME_ERROR", "승인된 자료를 읽을 수 없습니다.")
        try:
            data = self.asset_source.read(asset_id)
        except Exception:  # noqa: BLE001 - no path or reason leaves this boundary
            raise AppError("RUNTIME_ERROR", "승인된 자료를 읽을 수 없습니다.") from None
        if (hashlib.sha256(data).hexdigest() != ref.get("digest")
                or (ref.get("bytes") is not None and len(data) != ref["bytes"])):
            raise AppError("RUNTIME_ERROR", "승인된 자료와 내용이 다릅니다.")
        return data

    # ---- observation evidence -----------------------------------------------
    def record_observation(self, access_id, generation, attempt_id, observation):
        access_id, generation, attempt_id = self._ids(access_id, generation, attempt_id)
        if (not isinstance(observation, dict) or set(observation) != {"source_revision", "facts", "fact"}
                or not isinstance(observation["source_revision"], str)
                or not 1 <= len(observation["source_revision"]) <= 80 or not isinstance(observation["facts"], dict)
                or not self._fact_ok(observation["fact"])):
            raise AppError("INVALID_REQUEST", "관측 기록 형식을 확인해 주세요.")
        try:
            size = len(json.dumps(observation["facts"], ensure_ascii=False, allow_nan=False).encode("utf-8"))
        except (TypeError, ValueError):
            raise AppError("INVALID_REQUEST", "관측 기록 형식을 확인해 주세요.") from None
        if size > _MAX_OBSERVATION_BYTES:
            raise AppError("INVALID_REQUEST", "관측 기록이 너무 큽니다.")
        with self.store.transaction() as conn:
            found = self._find(conn, access_id, generation, attempt_id, "VERIFYING", lock=True)
            source = {"kind": "MOCK", "environment": "MOCK", "revision": observation["source_revision"]}
            record_id = uuid4()
            now = conn.execute("SELECT CURRENT_TIMESTAMP AS now").fetchone()["now"].isoformat().replace("+00:00", "Z")
            fact = observation["fact"]
            view = {"source": source, "query_ref": str(uuid4()), "observation": {  # the shape the contract requires
                "path": fact["path"], "field_key": fact["field_key"], "applicability": "APPLICABLE",
                "verdict": "PRESENT", "value": fact["value"], "qualified": True, "evidence_refs": [str(record_id)],
                "observed_at": now, "source": source}}
            return write_history(
                conn, found["owner_id"], "OBSERVATION", str(found["work_id"]), found["goal_id"], view,
                proofs=[record_id], correlation={"access_id": access_id, "generation": generation,
                                                 "attempt_id": attempt_id},
                detail={"observation": observation["facts"]}, record_id=record_id)

    @staticmethod
    def _fact_ok(fact):
        return (isinstance(fact, dict) and set(fact) == {"field_key", "path", "value"}
                and fact["field_key"] in _FACT_VALUES and isinstance(fact["path"], str)
                and _POINTER.fullmatch(fact["path"]) is not None and _FACT_VALUES[fact["field_key"]](fact["value"]))

    def read_observation(self, access_id, generation, record_id):
        try:
            access_id = str(UUID(str(access_id)))
            record_id = UUID(str(record_id))
        except (ValueError, TypeError, AttributeError):
            raise _denied() from None
        if isinstance(generation, bool) or not isinstance(generation, int):
            raise _denied()
        with self.store.transaction() as conn:
            row = conn.execute("SELECT owner_ref, correlation, facts FROM history WHERE record_id=%s AND "
                               "record_kind='OBSERVATION'", (record_id,)).fetchone()
            if (row is None or row["correlation"].get("access_id") != access_id
                    or row["correlation"].get("generation") != generation):
                raise _denied()
            try:
                self.store.require_owner(conn, row["owner_ref"])
            except AppError:
                raise _denied() from None
            return {"correlation": row["correlation"], "facts": row["facts"].get("observation", {})}
