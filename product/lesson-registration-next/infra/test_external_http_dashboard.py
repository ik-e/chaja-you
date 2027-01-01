import json
from pathlib import Path


def flatten(panels):
    return [p for panel in panels for p in (panel, *flatten(panel.get("panels", [])))]


def test_external_http_panels_use_the_prometheus_datasource_and_have_unique_grid_positions():
    dashboard = json.loads((Path(__file__).parent / "runtime" / "monitoring-dashboard.json").read_text(encoding="utf8"))
    panels = flatten(dashboard["panels"])
    assert len({panel["id"] for panel in panels}) == len(panels)
    external = [p for p in panels if any("browser_external_http_" in t.get("expr", "") for t in p.get("targets", []))]
    assert len(external) == 9
    for p in external:
        assert p["datasource"]["uid"] == "chaja-dev-prom"
        assert p["description"]
        section = next(r["panels"] for r in dashboard["panels"] if p in r.get("panels", []))
        for other in section:
            if p is other:
                continue
            a, b = p["gridPos"], other["gridPos"]
            assert (a["x"] + a["w"] <= b["x"] or b["x"] + b["w"] <= a["x"]
                    or a["y"] + a["h"] <= b["y"] or b["y"] + b["h"] <= a["y"])
    queries = "\n".join(t["expr"] for p in external for t in p["targets"])
    assert 'status_code=~"403|429"' in queries
    assert 'destination="primary"' in queries
    assert 'browser_external_http_observation_up' in queries
    assert 'route_class="auth_candidate"' in queries
    assert 'browser_external_http_trace_dropped_total' in queries
    assert 'or vector(0)' not in queries  # missing observation is not zero


def test_dashboard_is_grouped_and_limits_cohort_and_latency_interpretation():
    dashboard = json.loads((Path(__file__).parent / "runtime" / "monitoring-dashboard.json").read_text(encoding="utf8"))
    panels = {p["id"]: p for p in flatten(dashboard["panels"])}
    assert len([p for p in panels.values() if p["type"] == "row"]) == 5
    assert ">= 20" in panels[4]["targets"][0]["expr"]
    assert "conversion-form" not in panels[4]["targets"][0]["expr"]
    assert "chaja_ops_cohort_accepted_goals" in panels[58]["targets"][0]["expr"]
    assert "chaja_ops_report_timestamp_seconds <= 720" in panels[58]["targets"][0]["expr"]
    assert "structure_recovery_events_total" in panels[60]["targets"][0]["expr"]
    for panel in panels.values():
        for target in panel.get("targets", []):
            expr = target["expr"]
            assert "account_id" not in expr and "client_ip" not in expr
