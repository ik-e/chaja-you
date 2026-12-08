"""Stage 3 lesson API service on a disposable PostgreSQL cluster (see test_foundation)."""
import concurrent.futures
from pathlib import Path
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_foundation import FoundationTests, AppError, PostgresStore  # noqa: E402,F401
from lesson_registration.app.store.pg_lessons import PgLessons  # noqa: E402


def content(price):
    return {"schema_version": "v2", "common": {"lesson.title": {"presence": "VALUE", "value": str(price)}}, "overrides": {}}


def save(mode="UPDATE", base=0, gen=0, edit=None, token="t1", price=200000, **extra):
    return {"base_revision": base, "draft_generation": gen, "content": content(price),
            "save_token": token, "edit_id": edit, "mode": mode, "trigger": "EXPLICIT", **extra}


class LessonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FoundationTests.setUpClass.__func__(cls)
        cls.api = PgLessons(cls.store)

    def new_owner(self):
        owner = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) "
                         "VALUES (%s,'mock',%s,'ACTIVE')", (owner, str(owner)))
        return owner

    def setUp(self):
        self.owner, self.lesson = self.new_owner(), uuid4()

    def create(self, token="t1", price=200000):
        body, status = self.api.save_draft(self.owner, self.lesson, save("CREATE", token=token, price=price))
        self.assertEqual(status, 200)
        return body["receipt"]

    def count_receipts(self, kind):
        with self.store.transaction() as conn:
            return conn.execute("SELECT count(*) AS n FROM command_records WHERE owner_id=%s AND command_kind=%s",
                                (self.owner, kind)).fetchone()["n"]

    def test_create_read_and_list(self):
        receipt = self.create()
        self.assertEqual((receipt["kind"], receipt["state"], receipt["draft_generation"], receipt["changed"]),
                         ("DRAFT_SAVE", "COMMITTED", 1, True))
        draft = self.api.read_draft(self.owner, self.lesson)
        self.assertEqual((draft["base_revision"], draft["draft_generation"], draft["save_token"]), (0, 1, "t1"))
        self.assertEqual(draft["content"], content(200000))
        detail = self.api.get_lesson(self.owner, self.lesson, include_latest=True)
        self.assertEqual(detail["copies"], {"latest": False, "draft": True, "applied": False})
        self.assertNotIn("latest", detail)
        self.assertEqual(len(self.api.list_lessons(self.owner, {"view": "DRAFT"})["items"]), 1)
        self.assertEqual(self.api.list_lessons(self.owner, {"view": "LATEST"})["items"], [])

    def test_list_cursor(self):
        for _ in range(3):
            self.api.save_draft(self.owner, uuid4(), save("CREATE", token=str(uuid4())))
        first = self.api.list_lessons(self.owner, {"view": "ALL", "limit": 2})
        self.assertEqual(len(first["items"]), 2)
        rest = self.api.list_lessons(self.owner, {"view": "ALL", "limit": 2, "cursor": first["next_cursor"]})
        self.assertEqual(len(rest["items"]), 1)
        self.assertNotIn("next_cursor", rest)
        with self.assertRaises(AppError):
            self.api.list_lessons(self.owner, {"view": "DRAFT", "cursor": first["next_cursor"]})

    def test_update_and_no_change(self):
        edit = self.create()["edit_id"]
        body, _ = self.api.save_draft(self.owner, self.lesson, save(gen=1, edit=edit, token="t2", price=210000))
        self.assertEqual((body["receipt"]["draft_generation"], body["receipt"]["changed"]), (2, True))
        self.assertEqual(body["current_draft"]["save_token"], "t2")
        same, _ = self.api.save_draft(self.owner, self.lesson, save(gen=2, edit=edit, token="t3", price=210000))
        self.assertEqual((same["receipt"]["draft_generation"], same["receipt"]["changed"]), (2, False))
        self.assertEqual(self.api.read_draft(self.owner, self.lesson)["save_token"], "t2")

    def test_stale_rejection_consumes_nothing(self):
        edit = self.create()["edit_id"]
        with self.assertRaises(AppError) as ctx:
            self.api.save_draft(self.owner, self.lesson, save(gen=5, edit=edit, token="t9"))
        self.assertEqual(ctx.exception.code, "DRAFT_BASIS_CONFLICT")
        self.assertEqual(ctx.exception.to_view()["draft_generation"], 1)
        self.assertEqual(self.count_receipts("DRAFT_SAVE"), 1)
        with self.assertRaises(AppError):  # UPDATE never creates a missing lesson
            self.api.save_draft(self.owner, uuid4(), save(gen=0, token="t8"))

    def test_lost_response_keeps_past_receipt_and_current_draft_separate(self):
        edit = self.create(token="t1", price=200000)["edit_id"]
        self.api.save_draft(self.owner, self.lesson, save(gen=1, edit=edit, token="t2", price=220000))
        replay, status = self.api.save_draft(self.owner, self.lesson, save("CREATE", token="t1", price=200000))
        self.assertEqual(status, 200)
        self.assertEqual((replay["receipt"]["draft_generation"], replay["receipt"]["changed"]), (1, True))
        looked, code = self.api.command_result(self.owner, "DRAFT_SAVE", "t1")
        self.assertEqual((code, looked["draft_generation"]), (200, 1))
        self.assertEqual(self.api.read_draft(self.owner, self.lesson)["content"], content(220000))
        with self.assertRaises(AppError) as ctx:
            self.api.save_draft(self.owner, self.lesson, save("CREATE", token="t1", price=999))
        self.assertEqual(ctx.exception.code, "IDEMPOTENCY_CONFLICT")

    def test_commit_keeps_draft_and_discard_keeps_latest(self):
        edit = self.create()["edit_id"]
        args = {"mode": "FROM_DRAFT", "request_key": "c1", "base_revision": 0,
                "draft_generation": 1, "edit_id": edit}
        receipt, status = self.api.commit_latest(self.owner, self.lesson, args)
        self.assertEqual((status, receipt["latest_change_no"], receipt["changed"], receipt["draft_generation"]),
                         (200, 1, True, 1))
        draft = self.api.read_draft(self.owner, self.lesson)
        self.assertEqual((draft["edit_id"], draft["current_latest_revision"]), (edit, 1))  # OG-D2
        again, status = self.api.commit_latest(self.owner, self.lesson, args)
        self.assertEqual((status, again["command_id"]), (200, receipt["command_id"]))
        same, _ = self.api.commit_latest(self.owner, self.lesson, {**args, "request_key": "c2"})
        self.assertEqual((same["changed"], same["latest_change_no"]), (False, 1))
        discarded, _ = self.api.discard_draft(self.owner, self.lesson, {
            "draft_generation": 1, "edit_id": edit, "request_key": "d1"})
        self.assertEqual(discarded["draft_generation"], 2)
        closed = self.api.read_draft(self.owner, self.lesson)
        self.assertEqual((closed["edit_id"], closed["save_token"], closed["base_revision"],
                          closed["draft_generation"], "content" in closed), (None, None, 1, 2, False))
        detail = self.api.get_lesson(self.owner, self.lesson, include_latest=True)
        self.assertEqual(detail["latest"], {"revision": 1, "content": content(200000)})
        self.assertFalse(detail["copies"]["draft"])

    def test_discard_replay_never_deletes_new_edit(self):
        edit = self.create()["edit_id"]
        # Keep a LATEST copy so this exercises non-final DRAFT removal.
        self.api.commit_latest(self.owner, self.lesson, {
            "mode": "FROM_DRAFT", "request_key": "c-before-discard", "base_revision": 0,
            "draft_generation": 1, "edit_id": edit})
        args = {"draft_generation": 1, "edit_id": edit, "request_key": "d1"}
        first, _ = self.api.discard_draft(self.owner, self.lesson, args)
        new, _ = self.api.save_draft(self.owner, self.lesson,
                                     save(base=1, gen=2, edit=None, token="t5", price=1))
        replay, status = self.api.discard_draft(self.owner, self.lesson, args)
        self.assertEqual((status, replay["command_id"]), (200, first["command_id"]))
        self.assertEqual(self.api.read_draft(self.owner, self.lesson)["edit_id"], new["receipt"]["edit_id"])
        with self.assertRaises(AppError) as ctx:  # absent/stale target is not inferred success
            self.api.discard_draft(self.owner, self.lesson, {**args, "request_key": "d2"})
        self.assertEqual(ctx.exception.code, "DRAFT_BASIS_CONFLICT")

    def test_discarding_last_copy_retires_and_preserves_it(self):
        created = self.create()
        receipt, status = self.api.discard_draft(self.owner, self.lesson, {
            "draft_generation": 1, "edit_id": created["edit_id"], "request_key": "d-last"})
        self.assertEqual(status, 200)
        self.assertEqual((receipt["draft_removed"], receipt["lesson_retired"], receipt["lifecycle"]),
                         (False, True, "DELETED"))
        with self.store.transaction() as conn:
            row = conn.execute("SELECT lifecycle,copies FROM lessons WHERE owner_id=%s AND lesson_id=%s",
                               (self.owner, self.lesson)).fetchone()
        self.assertEqual(row["lifecycle"], "DELETED")
        self.assertEqual(row["copies"]["DRAFT"]["edit_id"], created["edit_id"])

    def test_create_and_update_content_commit(self):
        body, _ = self.api.commit_latest(self.owner, self.lesson,
                                         {"mode": "CREATE", "request_key": "c1", "content": content(1)})
        self.assertEqual((body["latest_change_no"], body["draft_generation"]), (1, 0))
        self.assertFalse(self.api.get_lesson(self.owner, self.lesson)["copies"]["draft"])
        upd, _ = self.api.commit_latest(self.owner, self.lesson, {
            "mode": "UPDATE_CONTENT", "request_key": "c2", "base_revision": 1, "content": content(2)})
        self.assertEqual(upd["latest_change_no"], 2)
        with self.assertRaises(AppError) as ctx:
            self.api.commit_latest(self.owner, self.lesson, {
                "mode": "UPDATE_CONTENT", "request_key": "c3", "base_revision": 1, "content": content(3)})
        self.assertEqual(ctx.exception.code, "DRAFT_BASIS_CONFLICT")
        self.assertEqual(ctx.exception.current_revision, 2)

    def test_owner_isolation_and_receipt_lookup(self):
        self.create()
        other = self.new_owner()
        for call in (lambda: self.api.read_draft(other, self.lesson),
                     lambda: self.api.get_lesson(other, self.lesson),
                     lambda: self.api.save_draft(other, self.lesson, save(gen=1, edit=str(uuid4()), token="x")),
                     lambda: self.api.command_result(other, "DRAFT_SAVE", "t1")):
            with self.assertRaises(AppError) as ctx:
                call()
            self.assertEqual(ctx.exception.code, "NOT_FOUND")
        with self.assertRaises(AppError):
            self.api.command_result(self.owner, "DRAFT_SAVE", "x" * 65)

    def test_concurrent_same_save_writes_once(self):
        edit = self.create()["edit_id"]
        args = save(gen=1, edit=edit, token="race", price=5)
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            results = list(pool.map(lambda _: self.api.save_draft(self.owner, self.lesson, args), range(6)))
        self.assertEqual(len({r[0]["receipt"]["command_id"] for r in results}), 1)
        self.assertEqual(sum(1 for r in results if r[0]["receipt"]["changed"]), 6)
        self.assertEqual(self.api.read_draft(self.owner, self.lesson)["draft_generation"], 2)

    def test_concurrent_same_key_latest_commit_makes_one_revision_and_one_receipt(self):
        """The case the old SQLite test missed: eight callers, one request key, every commit mode, repeated.

        Reservation and confirmation are one transaction here, so no caller can ever see a half-finished
        "reserved" answer: every caller gets the same confirmed receipt, and the lesson gains exactly one revision."""
        def race(owner, lesson, args):
            with concurrent.futures.ThreadPoolExecutor(8) as pool:
                return list(pool.map(lambda _: self.api.commit_latest(owner, lesson, args), range(8)))

        def receipts(owner, key):
            with self.store.transaction() as conn:
                return conn.execute("SELECT count(*) AS n FROM command_records WHERE owner_id=%s AND "
                                    "command_kind='LATEST_COMMIT' AND request_key=%s", (owner, key)).fetchone()["n"]
        for round_no in range(25):
            owner, lesson = self.new_owner(), uuid4()
            results = race(owner, lesson, {"mode": "CREATE", "request_key": "k", "content": content(1)})
            self.assertEqual({status for _, status in results}, {200}, (round_no, "CREATE"))
            self.assertEqual(len({body["command_id"] for body, _ in results}), 1, (round_no, "CREATE"))
            self.assertEqual(self.api.get_lesson(owner, lesson, include_latest=True)["latest"]["revision"], 1)
            self.assertEqual(receipts(owner, "k"), 1)
            results = race(owner, lesson, {"mode": "UPDATE_CONTENT", "request_key": "u", "base_revision": 1,
                                           "content": content(2)})
            self.assertEqual({status for _, status in results}, {200}, (round_no, "UPDATE_CONTENT"))
            self.assertEqual(len({body["command_id"] for body, _ in results}), 1, (round_no, "UPDATE_CONTENT"))
            self.assertEqual(self.api.get_lesson(owner, lesson, include_latest=True)["latest"]["revision"], 2)
            self.assertEqual(receipts(owner, "u"), 1)
            owner2, lesson2 = self.new_owner(), uuid4()
            edit = self.api.save_draft(owner2, lesson2, save("CREATE", token="t1", price=5))[0]["receipt"]["edit_id"]
            results = race(owner2, lesson2, {"mode": "FROM_DRAFT", "request_key": "d", "base_revision": 0,
                                             "draft_generation": 1, "edit_id": edit})
            self.assertEqual({status for _, status in results}, {200}, (round_no, "FROM_DRAFT"))
            self.assertEqual(len({body["command_id"] for body, _ in results}), 1, (round_no, "FROM_DRAFT"))
            self.assertEqual(self.api.get_lesson(owner2, lesson2, include_latest=True)["latest"]["revision"], 1)
            self.assertEqual(receipts(owner2, "d"), 1)

    def legacy_open_draft(self, generation=3):
        """A verified imported open draft: positive generation, real content, no save token (DR-01)."""
        edit = str(uuid4())
        with self.store.transaction() as conn:
            conn.execute(
                "INSERT INTO lessons(lesson_id,owner_id,lifecycle,copies,draft_generation,last_save_token) "
                "VALUES (%s,%s,'ACTIVE',%s,%s,NULL)", (self.lesson, self.owner, __import__("psycopg").types.json.Jsonb(
                    {"DRAFT": {"edit_id": edit, "base_revision": 0, "content": content(200000)}}), generation))
        return edit

    def test_legacy_draft_without_token_is_readable_and_normalised_only_by_a_valid_save(self):
        edit = self.legacy_open_draft()
        draft = self.api.read_draft(self.owner, self.lesson)
        self.assertEqual((draft["edit_id"], draft["save_token"], draft["draft_generation"]), (edit, None, 3))
        self.assertEqual(draft["content"], content(200000))
        self.assertEqual(self.api.get_lesson(self.owner, self.lesson)["copies"]["draft"], True)
        # a stale or conflicting save never normalises the token (DR-02)
        with self.assertRaises(AppError) as ctx:
            self.api.save_draft(self.owner, self.lesson, save(gen=2, edit=edit, token="n0"))
        self.assertEqual(ctx.exception.code, "DRAFT_BASIS_CONFLICT")
        self.assertIsNone(self.api.read_draft(self.owner, self.lesson)["save_token"])
        # the first valid save with identical content still establishes a real token: changed=true, one increment
        body, _ = self.api.save_draft(self.owner, self.lesson, save(gen=3, edit=edit, token="n1", price=200000))
        self.assertEqual((body["receipt"]["changed"], body["receipt"]["draft_generation"],
                          body["receipt"]["edit_id"]), (True, 4, edit))
        self.assertEqual(body["current_draft"]["save_token"], "n1")  # strict Draft only now that a token exists
        # from then on an equal save is a no-change
        same, _ = self.api.save_draft(self.owner, self.lesson, save(gen=4, edit=edit, token="n2", price=200000))
        self.assertEqual((same["receipt"]["changed"], same["receipt"]["draft_generation"]), (False, 4))
        self.assertEqual(self.api.read_draft(self.owner, self.lesson)["save_token"], "n1")

    def test_legacy_draft_replay_and_commit_do_not_invent_a_token(self):
        edit = self.legacy_open_draft(generation=1)
        receipt, _ = self.api.commit_latest(self.owner, self.lesson, {
            "mode": "FROM_DRAFT", "request_key": "c1", "base_revision": 0, "draft_generation": 1, "edit_id": edit})
        self.assertEqual((receipt["latest_change_no"], receipt["draft_generation"]), (1, 1))
        draft = self.api.read_draft(self.owner, self.lesson)  # confirming never rewrites the open draft
        self.assertEqual((draft["edit_id"], draft["save_token"]), (edit, None))
        with self.assertRaises(AppError):  # no old receipt is inferred for a token that never existed
            self.api.command_result(self.owner, "DRAFT_SAVE", "never-used")

    def test_retired_lesson_blocks_new_save_but_old_receipt_readable(self):
        self.create()
        with self.store.transaction() as conn:
            conn.execute("UPDATE lessons SET lifecycle='DELETING' WHERE lesson_id=%s", (self.lesson,))
        with self.assertRaises(AppError) as ctx:
            self.api.save_draft(self.owner, self.lesson, save(gen=1, edit=str(uuid4()), token="late"))
        self.assertEqual(ctx.exception.code, "INVALID_PHASE")
        self.assertEqual(self.api.command_result(self.owner, "DRAFT_SAVE", "t1")[1], 200)


if __name__ == "__main__":
    unittest.main()
