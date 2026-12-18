"""TASK-072 v0.8 V11 저장 프로세스 종료 후 재조회 시험 (Windows/POSIX).

실행: python -I -X utf8 TASK-072_v0.8-v11-postgres-restart-tests-20261218.py
기존 저장 시험과 같은 포트(기본 55433)를 사용하므로 두 시험은 순차 실행한다.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess
import sys
from threading import Event
import time
import unittest


HERE = Path(__file__).resolve().parent
spec = spec_from_file_location(
    "postgres_save", HERE / "TASK-072_v0.8-v11-postgres-save-tests-20261218.py"
)
save = module_from_spec(spec)
spec.loader.exec_module(save)


def wait_until(check, timeout=10):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = check()
        if result:
            return result
        time.sleep(0.025)
    raise TimeoutError("정해진 시간 안에 PostgreSQL 시험 상태를 확인하지 못했습니다.")


class Checkpoint:
    def __init__(self, marker, stage, backend_pid):
        self.marker = marker
        self.stage = stage
        self.backend_pid = backend_pid

    def set(self):
        pending = self.marker.with_suffix(".tmp")
        pending.write_text(json.dumps([self.stage, self.backend_pid]), encoding="utf-8")
        pending.replace(self.marker)
        Event().wait(30)
        raise TimeoutError("부모 프로세스가 자식 프로세스를 종료하지 않았습니다.")


def worker(payload_path):
    job = json.loads(payload_path.read_text(encoding="utf-8"))
    save.URL = job["url"]
    with save.PostgresCluster.open_connection(job["dsn"]) as conn:
        checkpoint = Checkpoint(Path(job["marker"]), job["stage"], conn.info.backend_pid)
        if job["stage"] == "before_commit":
            save.save_version(conn, job["base"], job["row_id"], job["pages"], started=checkpoint)
        else:
            save.save_version(conn, job["base"], job["row_id"], job["pages"])
            checkpoint.set()


class V11PostgresRestart(save.PostgresCluster):
    def lookup(self, conn, version, new_pages):
        rows = conn.execute(
            "SELECT reference->'pages' FROM platforms "
            "WHERE homepage_url=%s AND (reference->>'version')::bigint=%s",
            (save.URL, version),
        ).fetchall()
        if not rows:
            return "NOT_FOUND", 0
        return (
            "FOUND_SAME_DIGEST" if save.digest(rows[0][0]) == save.digest(new_pages)
            else "FOUND_DIFFERENT_DIGEST", len(rows)
        )

    @contextmanager
    def paused_worker(self, stage, base, row_id, new_pages):
        marker = self.tmp / f"{self._testMethodName}.ready"
        payload = marker.with_suffix(".json")
        payload.write_text(json.dumps({
            "dsn": self.dsn, "url": save.URL, "base": base, "row_id": row_id,
            "pages": new_pages, "stage": stage, "marker": str(marker),
        }), encoding="utf-8")
        with subprocess.Popen(
            [sys.executable, "-I", "-X", "utf8", str(Path(__file__).resolve()),
             "--worker", str(payload)],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        ) as child:
            def read_checkpoint():
                if child.poll() is not None:
                    error = child.stderr.read().decode("utf-8", errors="replace")
                    self.fail(f"자식이 체크포인트 전에 종료됐습니다. {error}")
                if marker.exists():
                    return json.loads(marker.read_text(encoding="utf-8"))
                return None

            try:
                observed_stage, pid = wait_until(read_checkpoint)
                self.assertEqual(observed_stage, stage)
                yield pid
                self.assertIsNone(child.poll(), "체크포인트에서 부모가 종료하기 전에 자식이 끝났습니다.")
            finally:
                if child.poll() is None:
                    child.kill()
                child.wait(timeout=5)

    def run_interruption(self, stage, restore):
        with self.connect() as conn:
            base, row_id = 1, self.v1_id
            previous_pages = conn.execute(
                "SELECT reference->'pages' FROM platforms WHERE id=%s", (self.v1_id,)
            ).fetchone()[0]
            new_pages = save.pages("v2")
            if restore:
                base, row_id = 2, save.save_version(conn, 1, self.v1_id, new_pages)
                self.assertNotEqual(save.digest(new_pages), save.digest(previous_pages))
                new_pages = previous_pages

        target_version = base + 1
        committed = stage == "after_commit"
        initial_result = ("FOUND_SAME_DIGEST", 1) if committed else ("NOT_FOUND", 0)
        with self.paused_worker(stage, base, row_id, new_pages):
            with self.connect() as conn:
                self.assertEqual(self.lookup(conn, target_version, new_pages), initial_result)
                self.assertEqual(self.max_version(conn), target_version if committed else base)

        # 새 연결로 M07C/복구 저장 불명 조회를 수행한다.
        with self.connect() as conn:
            conn.execute("SET statement_timeout = '5s'")
            observed = self.lookup(conn, target_version, new_pages)
            self.assertEqual(observed, initial_result)
            if observed[0] == "NOT_FOUND":
                save.save_version(conn, base, row_id, new_pages)
            else:
                # 실수로 같은 요청을 다시 보내도 stale base에서 중단해야 한다.
                with self.assertRaises(save.Stale):
                    save.save_version(conn, base, row_id, new_pages)
            self.assertEqual(self.lookup(conn, target_version, new_pages), ("FOUND_SAME_DIGEST", 1))
            self.assertEqual(self.max_version(conn), target_version)
            if restore:
                retained = conn.execute(
                    "SELECT reference->'pages' FROM platforms WHERE id=%s", (self.v1_id,)
                ).fetchone()[0]
                self.assertEqual(retained, previous_pages)
                restored = conn.execute(
                    "SELECT reference->'pages' FROM platforms WHERE homepage_url=%s "
                    "AND (reference->>'version')::bigint=%s", (save.URL, target_version)
                ).fetchone()[0]
                self.assertEqual(restored, retained)

    def test_R1_update_terminated_before_commit(self):
        self.run_interruption("before_commit", restore=False)

    def test_R2_update_terminated_after_commit(self):
        self.run_interruption("after_commit", restore=False)

    def test_R3_restore_terminated_before_commit(self):
        self.run_interruption("before_commit", restore=True)

    def test_R4_restore_terminated_after_commit(self):
        self.run_interruption("after_commit", restore=True)

    def test_R5_killed_session_releases_lock_for_waiting_writer(self):
        new_pages = save.pages("v2")
        with self.connect() as waiter, ThreadPoolExecutor(max_workers=1) as pool:
            waiter.execute("SET statement_timeout = '8s'")
            waiter_pid = waiter.info.backend_pid
            with self.paused_worker("before_commit", 1, self.v1_id, new_pages) as pid:
                pending = pool.submit(save.save_version, waiter, 1, self.v1_id, new_pages)
                with self.connect() as observer:
                    wait_until(lambda: pid in observer.execute(
                        "SELECT pg_blocking_pids(%s)", (waiter_pid,)
                    ).fetchone()[0], timeout=5)
                    self.assertFalse(pending.done())
            self.assertIsInstance(pending.result(timeout=10), int)
        with self.connect() as observer:
            self.assertEqual(self.lookup(observer, 2, new_pages), ("FOUND_SAME_DIGEST", 1))
            self.assertEqual(self.max_version(observer), 2)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]:
        worker(Path(sys.argv[2]))
    else:
        if save.SKIP:
            raise RuntimeError(save.SKIP)
        unittest.main(verbosity=2)
