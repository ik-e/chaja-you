"""Classify real PostgreSQL cases by their transitive fixture dependency.

Both R03 and R05 use pg_conninfo. Keep the selection tied to the actual
fixture rather than team directories so future consumers are included.
"""
import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items):
    for item in items:
        if "pg_conninfo" in getattr(item, "fixturenames", ()):
            item.add_marker(pytest.mark.postgres)
