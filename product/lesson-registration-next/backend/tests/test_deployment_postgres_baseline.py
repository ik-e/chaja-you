from pathlib import Path

from app.adapters.postgres import migrate


def test_v12_schema_is_pinned_and_contains_the_contract_tables():
    ddl = migrate._ddl()
    assert "CREATE TABLE accounts" in ddl
    assert "CREATE TABLE lessons" in ddl
    assert "CREATE TABLE platforms" in ddl
    assert "CREATE TABLE operations" in ddl
    assert "BEGIN;" not in ddl[:32]
    assert "COMMIT;" not in ddl[-32:]
    assert migrate.SCHEMA_VERSION == 12
    assert Path(migrate.SCHEMA_FILE).is_file()


def test_postgres_version_runner_refuses_to_use_an_unpinned_file(monkeypatch):
    monkeypatch.setattr(migrate, "SCHEMA_SHA256", "0" * 64)
    try:
        migrate._ddl()
    except RuntimeError as exc:
        assert "digest" in str(exc)
    else:
        raise AssertionError("modified V12 schema was accepted")
