import json
import tempfile
import unittest
import threading
import urllib.request
import urllib.error
from http.server import HTTPServer
from pathlib import Path
from unittest.mock import patch

import publish_monitoring_alerts as a


def payload(status="firing",fp="0123456789abcdef"):
    labels={"alertname":"RootDiskCapacityWarning","severity":"warning","token":"secret"}
    return {"status":status,"groupLabels":labels,"alerts":[{"labels":labels,
             "fingerprint":fp,"annotations":{"summary":"private information"},
             "generatorURL":"https://user:pass@internal.local"}]}


class TestPublisher(unittest.TestCase):
    def test_safe_message_fixed_topic_and_no_caller_fields(self):
        _, message = a.normalize(payload())
        self.assertIn("RootDiskCapacityWarning",message)
        self.assertNotIn("secret",message)
        self.assertNotIn("private information",message)
        self.assertNotIn("internal.local",message)
        with patch.object(a.subprocess,"run") as command:
            command.return_value.returncode=0
            self.assertTrue(a.publish(message))
            argv=command.call_args.args[0]
            self.assertEqual(argv[argv.index("--topic-arn")+1],a.TOPIC)
            self.assertEqual(argv[argv.index("--message")+1],message)
            self.assertEqual(command.call_args.kwargs["timeout"],15)

    def test_reject_unsupported_and_inconsistent_label(self):
        p=payload()
        p["groupLabels"]["alertname"]="Arbitrary"
        with self.assertRaises(ValueError): a.normalize(p)

    def test_persistent_dedup_resolved_and_repeat(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/"test.sqlite3"
            messages=[]
            send=lambda s: messages.append(s) or True
            self.assertEqual(a.handle(db,payload(),now=10000,send=send),200)
            self.assertEqual(a.handle(db,payload(),now=10001,send=send),200)
            self.assertEqual(len(messages),1)
            self.assertEqual(a.handle(db,payload("resolved"),now=10002,send=send),200)
            self.assertEqual(a.handle(db,payload(),now=12001,send=send),200)
            self.assertEqual(len(messages),3)

    def test_authenticated_loopback_http_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            server=HTTPServer(("127.0.0.1",0),a.Handler)
            server.db=Path(tmp)/"state.sqlite3"
            server.token="synthetic-token-only"
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            def request(data, token=None):
                headers={"Content-Type":"application/json"}
                if token: headers["Authorization"]="Bearer "+token
                req=urllib.request.Request(f"http://127.0.0.1:{server.server_port}/alerts", data=json.dumps(data).encode(), headers=headers)
                try:
                    with urllib.request.urlopen(req,timeout=3) as result: return result.status
                except urllib.error.HTTPError as error: return error.code
            try:
                with patch.object(a,"handle",side_effect=lambda db,p: a.normalize(p) and 200) as handler:
                    self.assertEqual(request(payload()),401)
                    self.assertEqual(request(payload(),"wrong-token"),401)
                    self.assertEqual(request(payload(),server.token),200)
                    self.assertEqual(request({},server.token),400)
                    self.assertEqual(handler.call_count,2)
            finally:
                server.shutdown()
                server.server_close()
                thread.join()

    def test_failure_bounded_by_event_and_global_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/"test.sqlite3"
            send=lambda _: False
            for t in range(a.MAX_ATTEMPTS):
                self.assertEqual(a.handle(db,payload(),now=10000+t,send=send),503)
            self.assertEqual(a.handle(db,payload(),now=10010,send=send),429)
            for t in range(a.MAX_PER_WINDOW-a.MAX_ATTEMPTS):
                self.assertEqual(a.handle(db,payload(fp=f"{t+1:016x}"),now=10020+t,send=send),503)
            self.assertEqual(a.handle(db,payload(fp="ffffffffffffffff"),now=10030,send=send),429)


if __name__=="__main__":
    unittest.main()


def test_publisher_allowlist_matches_rules_and_all_expected_phases():
    import re
    text = (Path(__file__).parent / "monitoring-alerts.yml").read_text(encoding="utf8")
    rule_names = set(re.findall(r"^\s*- alert: (\w+)\s*$", text, re.M))
    assert rule_names == a.NAMES
    for name in rule_names:
        for phase in ("firing", "resolved"):
            p = payload(phase)
            p["groupLabels"]["alertname"] = name
            if name == "ExternalPlatformResponseProblem":
                p["groupLabels"]["platform"] = "kmong"
            _, msg = a.normalize(p)
            assert name in msg and phase in msg


def test_failed_sns_and_dedupe_have_safe_distinct_log_records(tmp_path, caplog):
    import logging

    caplog.set_level(logging.INFO)
    db = tmp_path / "attempt.sqlite3"
    assert a.handle(db, payload(), now=10000, send=lambda _: False) == 503
    assert a.handle(db, payload(), now=10001, send=lambda _: True) == 200
    assert a.handle(db, payload(), now=10002, send=lambda _: False) == 200
    for result in ("publish_unconfirmed", "sns_accepted", "deduplicated"):
        assert f"result={result}" in caplog.text
    assert "private information" not in caplog.text
    assert "0123456789abcdef" not in caplog.text
    assert "internal.local" not in caplog.text


def test_external_platform_scope_dedup_and_resolution_semantics(tmp_path):
    import copy
    p = payload()
    p["groupLabels"]["alertname"] = "ExternalPlatformResponseProblem"
    p["groupLabels"]["platform"] = "kmong"
    second = copy.deepcopy(p)
    second["groupLabels"]["platform"] = "soomgo"
    db = tmp_path / "dedup.sqlite3"
    messages = []
    def send(msg):
        messages.append(msg)
        return True
    assert a.handle(db, p, now=10000, send=send) == 200
    assert a.handle(db, p, now=10001, send=send) == 200
    assert a.handle(db, second, now=10002, send=send) == 200
    assert len(messages) == 2
    assert "Platform: kmong" in messages[0]
    assert "Platform: soomgo" in messages[1]
    p["status"] = "resolved"
    assert a.handle(db, p, now=10003, send=send) == 200
    invalid = copy.deepcopy(p)
    invalid["groupLabels"]["platform"] = "hiphople"
    with __import__("pytest").raises(ValueError):
        a.normalize(invalid)
    unknown = payload("resolved")
    unknown["groupLabels"]["alertname"] = "NewUnknownExternalEffect"
    assert "NOT confirmed resolved" in a.normalize(unknown)[1]
