"""Offline positive-list policy checks. Does not contact AWS."""
from pathlib import Path
import json


def test_cloudfront_v2_logging_field_contract():
    p = Path(__file__).with_name("access-log-cloudfront-v2-fields.json")
    plan = json.loads(p.read_text(encoding="utf-8"))
    assert plan["activation"] == "manual_review_required_not_enabled"
    assert plan["output_format"] == "json"
    assert plan["recommended_retention_days"] == 7
    assert set(plan["recordFields"]) == {
        "date", "time", "timestamp(ms)", "c-ip", "cs-method", "sc-status",
        "time-taken", "x-edge-request-id", "x-edge-result-type",
        "x-edge-response-result-type", "x-edge-detailed-result-type",
        "cache-behavior-path-pattern",
    }


def test_origin_audit_retention_and_redaction_contract():
    root = Path(__file__).parent
    caddy = (root / "Caddyfile").read_text(encoding="utf-8")
    service = (root / "chaja-caddy.service").read_text(encoding="utf-8")
    assert "request delete" in caddy and "resp_headers delete" in caddy
    assert "exclude http.log.error" in caddy
    assert "mode 0600" in caddy and "roll_keep_for 168h" in caddy
    assert "roll_size 10MiB" in caddy and "roll_keep 7" in caddy
    assert "LogsDirectory=chaja-audit" in service and "LogsDirectoryMode=0700" in service
    assert caddy.count("header_up -X-Chaja-Origin-Secret") == 1
