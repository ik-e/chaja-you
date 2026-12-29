import json
from pathlib import Path


def test_external_http_panels_use_the_prometheus_datasource_and_have_unique_grid_positions():
    dashboard = json.loads((Path(__file__).parent / "runtime" / "monitoring-dashboard.json").read_text())
    panels = dashboard["panels"]
    assert len({panel["id"] for panel in panels}) == len(panels)
    external = [p for p in panels if any("browser_external_http_" in t.get("expr", "") for t in p.get("targets", []))]
    assert len(external) == 9
    for p in external:
        assert p["datasource"]["uid"] == "chaja-dev-prom"
        assert p["description"]
        for other in panels:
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
