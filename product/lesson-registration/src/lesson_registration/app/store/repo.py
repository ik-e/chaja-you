"""Row-level reads/writes for sources, assets and registrations. Callers own the transaction."""

from __future__ import annotations

import json
from psycopg import Connection

from .db import next_seq


def insert_asset(conn: Connection, owner_ref: str, asset: dict, blob: bytes, created_at: str) -> None:
    conn.execute(
        "INSERT INTO assets(asset_id, owner_ref, digest, mime, bytes, width, height, rights_confirmed, blob, created_at)"
        " VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (
            asset["asset_id"], owner_ref, asset["digest"], asset["mime"], asset["bytes"],
            asset["width"], asset["height"], int(asset["rights_confirmed"]), blob, created_at,
        ),
    )


def owned_asset_refs(conn: Connection, owner_ref: str, asset_ids: list[str]) -> dict[str, dict]:
    if not asset_ids:
        return {}
    rows = conn.execute(
        "SELECT * FROM assets WHERE owner_ref=%s AND asset_id = ANY(%s)", (owner_ref, asset_ids)
    ).fetchall()
    return {r["asset_id"]: _asset_ref(r) for r in rows}


def source_exists(conn: Connection, owner_ref: str, source_id: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sources WHERE owner_ref=%s AND source_id=%s", (owner_ref, source_id)
    ).fetchone()
    return row is not None


def insert_source(
    conn: Connection,
    owner_ref: str,
    source_id: str,
    previous_source_id: str | None,
    raw_text: str,
    asset_ids: list[str],
    created_at: str,
) -> None:
    conn.execute(
        "INSERT INTO sources(source_id, owner_ref, previous_source_id, raw_text, created_at, seq) VALUES (%s,%s,%s,%s,%s,%s)",
        (source_id, owner_ref, previous_source_id, raw_text, created_at, next_seq(conn, "sources")),
    )
    with conn.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO source_assets(source_id, asset_id, ord) VALUES (%s,%s,%s)",
            [(source_id, a, i) for i, a in enumerate(asset_ids)],
        )


def get_source(conn: Connection, owner_ref: str, source_id: str) -> dict | None:
    row = conn.execute(
        "SELECT * FROM sources WHERE owner_ref=%s AND source_id=%s", (owner_ref, source_id)
    ).fetchone()
    if row is None:
        return None
    assets = conn.execute(
        "SELECT a.* FROM source_assets sa JOIN assets a ON a.asset_id = sa.asset_id"
        " WHERE sa.source_id=%s ORDER BY sa.ord",
        (source_id,),
    ).fetchall()
    view = {
        "source_id": row["source_id"],
        "raw_text": row["raw_text"],
        "asset_refs": [_asset_ref(a) for a in assets],
        "created_at": row["created_at"],
    }
    if row["previous_source_id"]:
        view["previous_source_id"] = row["previous_source_id"]
    return view


def list_sources(
    conn: Connection, owner_ref: str, after: tuple[str, str] | None, limit: int
) -> list[dict]:
    """Contract H2 order: created_at DESC, then source_id DESC. ``after`` is the last (created_at, source_id) seen."""
    if after is None:
        return conn.execute(
            "SELECT source_id, raw_text, created_at FROM sources WHERE owner_ref=%s"
            " ORDER BY created_at DESC, source_id DESC LIMIT %s",
            (owner_ref, limit),
        ).fetchall()
    created_at, source_id = after
    return conn.execute(
        "SELECT source_id, raw_text, created_at FROM sources WHERE owner_ref=%s"
        " AND (created_at < %s OR (created_at = %s AND source_id < %s))"
        " ORDER BY created_at DESC, source_id DESC LIMIT %s",
        (owner_ref, created_at, created_at, source_id, limit),
    ).fetchall()


def get_asset_blob(conn: Connection, owner_ref: str, asset_id: str) -> bytes | None:
    row = conn.execute(
        "SELECT blob FROM assets WHERE owner_ref=%s AND asset_id=%s", (owner_ref, asset_id)
    ).fetchone()
    return None if row is None else bytes(row["blob"])


def _asset_ref(r: dict) -> dict:
    return {
        "asset_id": r["asset_id"],
        "digest": r["digest"],
        "mime": r["mime"],
        "bytes": r["bytes"],
        "width": r["width"],
        "height": r["height"],
        "rights_confirmed": bool(r["rights_confirmed"]),
    }


# ---------- registrations ----------
_REG_JSON = ("profile", "preparation", "answers", "auth", "target", "connection", "review")


def insert_registration(conn: Connection, owner_ref: str, reg: dict, now: str) -> None:
    conn.execute(
        "INSERT INTO registrations(registration_id, owner_ref, source_id, selector, support, profile_json,"
        " preparation_json, answers_json, revision, auth_json, target_json, connection_json, review_json,"
        " job_state, created_at, updated_at, seq) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (
            reg["registration_id"], owner_ref, reg["source_id"], reg["selector"], reg["support"],
            _dump(reg.get("profile")), _dump(reg["preparation"]), _dump(reg["answers"]), reg["revision"],
            _dump(reg["auth"]), _dump(reg.get("target")), _dump(reg.get("connection")),
            _dump(reg.get("review")), reg.get("job_state"), now, now, next_seq(conn, "registrations"),
        ),
    )


def get_registration(conn: Connection, owner_ref: str, registration_id: str) -> dict | None:
    row = conn.execute(
        "SELECT * FROM registrations WHERE owner_ref=%s AND registration_id=%s", (owner_ref, registration_id)
    ).fetchone()
    return None if row is None else _reg(row)


def update_registration_if(
    conn: Connection, owner_ref: str, reg: dict, expected_revision: int, now: str
) -> bool:
    """Compare-and-set on (revision, job_state IS NULL). Returns False if another writer won."""
    cur = conn.execute(
        "UPDATE registrations SET source_id=%s, selector=%s, support=%s, profile_json=%s, preparation_json=%s,"
        " answers_json=%s, revision=%s, auth_json=%s, target_json=%s, connection_json=%s, review_json=%s, updated_at=%s"
        " WHERE owner_ref=%s AND registration_id=%s AND revision=%s AND job_state IS NULL",
        (
            reg["source_id"], reg["selector"], reg["support"], _dump(reg.get("profile")),
            _dump(reg["preparation"]), _dump(reg["answers"]), reg["revision"], _dump(reg["auth"]),
            _dump(reg.get("target")), _dump(reg.get("connection")), _dump(reg.get("review")), now,
            owner_ref, reg["registration_id"], expected_revision,
        ),
    )
    return cur.rowcount == 1


def _dump(value) -> str | None:
    return None if value is None else json.dumps(value, ensure_ascii=False, sort_keys=True)


def _reg(row: dict) -> dict:
    out = {
        "registration_id": row["registration_id"],
        "owner_ref": row["owner_ref"],
        "source_id": row["source_id"],
        "selector": row["selector"],
        "support": row["support"],
        "revision": row["revision"],
        "job_state": row["job_state"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }
    for key in _REG_JSON:
        raw = row[f"{key}_json"]
        out[key] = None if raw is None else json.loads(raw)
    return out


def list_registrations(
    conn: Connection, owner_ref: str, after: tuple[str, str] | None, limit: int
) -> list[dict]:
    """H9 order: creation DESC, then registration_id DESC (same convention as H2)."""
    base = (
        "SELECT r.registration_id, r.source_id, r.profile_json, r.job_state, r.created_at, j.result_json"
        " FROM registrations r LEFT JOIN jobs j ON j.registration_id = r.registration_id WHERE r.owner_ref=%s"
    )
    if after is None:
        return conn.execute(base + " ORDER BY r.created_at DESC, r.registration_id DESC LIMIT %s",
                            (owner_ref, limit)).fetchall()
    created_at, rid = after
    return conn.execute(
        base + " AND (r.created_at < %s OR (r.created_at = %s AND r.registration_id < %s))"
        " ORDER BY r.created_at DESC, r.registration_id DESC LIMIT %s",
        (owner_ref, created_at, created_at, rid, limit),
    ).fetchall()
