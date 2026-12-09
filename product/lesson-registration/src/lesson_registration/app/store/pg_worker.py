"""Background worker: moves accepted work forward on PostgreSQL. It is the only caller of dispatch and judge.

One ``tick`` finds works with unfinished accepted goals and, per work, (1) recovers claims whose worker stopped,
(2) executes goals that are accepted and not yet claimed, (3) judges goals waiting for verification. Every step
is the same exactly-once service the tests exercise (claim before send, claim id on record), so several workers
or repeated ticks never execute a goal twice. A failure in one work never stops the others.
"""
import logging
import threading

from ..errors import AppError

log = logging.getLogger("lesson_registration.worker")


class PgWorker:
    def __init__(self, store, execution, result, *, interrupted_after_seconds=300, dispose_demo_work=None):
        self.store, self.execution, self.result = store, execution, result
        self.dispose_demo_work = dispose_demo_work
        self.interrupted_after_seconds = interrupted_after_seconds
        self._stop = threading.Event()
        self._thread = None

    def pending(self):
        with self.store.transaction() as conn:
            return [(r["owner_id"], r["work_id"]) for r in conn.execute(
                "SELECT owner_id, work_id FROM works WHERE accepted_at IS NOT NULL AND "
                "current_state::text ~ '\"phase\": \"(ACCEPTED|EXECUTING|VERIFYING)\"' "
                "ORDER BY updated_at, work_id LIMIT 200").fetchall()]

    def tick(self):
        """Returns the number of works that were processed without error."""
        done = 0
        try:
            self.store.expire_receipts()  # drop stored results past their expiry; reads already judge by time
        except AppError:
            log.warning("receipt cleanup skipped")
        for owner, work_id in self.pending():
            try:
                self.result.recover_interrupted(owner, work_id, self.interrupted_after_seconds)
                self.execution.dispatch(owner, work_id)
                judgments = self.result.judge(owner, work_id)
                if self.dispose_demo_work is not None:
                    self.dispose_demo_work(owner, work_id, [row["goal_id"] for row in judgments
                                                            if row["status"] == "JUDGED"])
                done += 1
            except AppError as exc:  # safe typed failure of one work; the rest continue
                log.warning("worker skipped work %s: %s", work_id, exc.code)
            except Exception:  # never take the worker down; details stay in the server log, not the API
                log.exception("worker failed on work %s", work_id)
        return done

    def start(self, interval=2.0):
        if self._thread is not None:
            return
        self._stop.clear()

        def loop():
            while not self._stop.wait(interval):
                try:
                    self.tick()
                except Exception:
                    log.exception("worker tick failed")

        self._thread = threading.Thread(target=loop, name="r03-worker", daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(10)
            self._thread = None
