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



def test_rds_redeployment_only_alters_existing_restricted_roles_password(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import MagicMock

    conn = MagicMock()
    conn.execute.side_effect = [
        SimpleNamespace(fetchone=lambda: (False, False, False, False, False, False, True)),
        SimpleNamespace(fetchone=lambda: (False,)),
        *[None] * 8,
    ]
    manager = MagicMock()
    manager.__enter__.return_value = conn
    monkeypatch.setattr(migrate.psycopg, "connect", lambda *args, **kwargs: manager)
    settings = SimpleNamespace(conninfo="postgresql://celladmin:synthetic@db/postgres", sslmode=None,
                               sslrootcert=None, connect_timeout_s=1)
    migrate._ensure_app_role(settings, "postgresql://chajayou_app:synthetic@db/postgres")
    commands = [str(call.args[0]) for call in conn.execute.call_args_list]
    alter = next(command for command in commands if "ALTER ROLE" in command)
    assert "PASSWORD" in alter
    assert "NOSUPERUSER" not in alter and "NOCREATEDB" not in alter and "NOCREATEROLE" not in alter


def test_rds_redeployment_rejects_existing_elevated_or_inheriting_role(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import MagicMock
    import pytest

    conn = MagicMock()
    conn.execute.side_effect = [
        SimpleNamespace(fetchone=lambda: (False, False, False, False, False, True, True)),
        SimpleNamespace(fetchone=lambda: (False,)),
    ]
    manager = MagicMock()
    manager.__enter__.return_value = conn
    monkeypatch.setattr(migrate.psycopg, "connect", lambda *args, **kwargs: manager)
    settings = SimpleNamespace(conninfo="postgresql://celladmin:synthetic@db/postgres", sslmode=None,
                               sslrootcert=None, connect_timeout_s=1)
    with pytest.raises(RuntimeError, match="elevated or inherited"):
        migrate._ensure_app_role(settings, "postgresql://chajayou_app:synthetic@db/postgres")
    assert conn.execute.call_count == 2


def test_purpose_migration_is_pinned_and_preserves_baseline():
    ddl = migrate._material_purpose_ddl()
    assert migrate.MATERIAL_PURPOSE_VERSION == 13
    assert "CREATE OR REPLACE FUNCTION valid_material_targets" in ddl
    assert "material purpose migration did not preserve existing lessons" in ddl
    assert "cover_image" in ddl and "curriculum_image" in ddl
    assert "CREATE TABLE" not in ddl
    assert migrate.SCHEMA_VERSION == 12


def test_purpose_migration_rejects_modified_bytes(monkeypatch):
    import pytest

    monkeypatch.setattr(migrate, "MATERIAL_PURPOSE_SHA256", "0" * 64)
    with pytest.raises(RuntimeError, match="digest"):
        migrate._material_purpose_ddl()

def test_filename_migration_is_pinned_and_preserves_v13_constraints(monkeypatch):
    import pytest

    ddl = migrate._material_filename_ddl()
    assert migrate.MATERIAL_FILENAME_VERSION == 14
    assert "CREATE OR REPLACE FUNCTION valid_material_targets" in ddl
    assert "cover_image" in ddl and "curriculum_image" in ddl
    assert "original_filename" in ddl
    assert "material filename migration did not preserve existing lessons" in ddl
    assert "CREATE TABLE" not in ddl
    monkeypatch.setattr(migrate, "MATERIAL_FILENAME_SHA256", "0" * 64)
    with pytest.raises(RuntimeError, match="digest"):
        migrate._material_filename_ddl()


def test_v13_database_is_upgraded_to_v14_without_reapplying_v13(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import MagicMock

    conn = MagicMock()
    conn.execute.side_effect = [
        None,
        SimpleNamespace(fetchone=lambda: ("chajayou.schema_migrations",)),
        None,
        SimpleNamespace(fetchall=lambda: [
            (12, migrate.SCHEMA_SHA256),
            (13, migrate.MATERIAL_PURPOSE_SHA256),
        ]),
        None, None, None, None, None, None,
    ]
    manager = MagicMock()
    manager.__enter__.return_value = conn
    monkeypatch.setattr(migrate.psycopg, "connect", lambda *args, **kwargs: manager)
    monkeypatch.setattr(migrate, "_ensure_app_role", lambda *args: None)
    settings = SimpleNamespace(conninfo="postgresql://celladmin:synthetic@db/postgres", sslmode=None,
                               sslrootcert=None, connect_timeout_s=1)
    assert migrate.apply_baseline(settings, "not-used") == "upgrade-material-filename"
    assert conn.execute.call_args_list[-5].args[0] == migrate._material_filename_ddl()
    assert conn.execute.call_args_list[-2].args[0] == migrate._curriculum_stage_ddl()
    assert conn.execute.call_args_list[-1].args[1] == (15, migrate.CURRICULUM_STAGE_SHA256)
