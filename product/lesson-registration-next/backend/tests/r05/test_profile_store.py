"""R05 FileSystemProfileStore: release gate (no retention by default), generation-scoped purge, safe deletion."""
import os

import pytest

from app.adapters.profile_store import FileSystemProfileStore, ProfileStoreError
from app.ports.external import ProfileStore, Tri


def test_protocol(tmp_path):
    assert isinstance(FileSystemProfileStore(tmp_path), ProfileStore)


def test_default_retains_nothing(tmp_path):
    store = FileSystemProfileStore(tmp_path)
    store.work_dir(10, account_id=1, platform_anchor=3)
    assert store.exists(1, 3) is False and store.list_retained() == []
    with pytest.raises(ProfileStoreError):
        store.retain(10, 1, 3, creation_task_id=10)           # release gate: retention disabled


def test_retention_needs_encrypted_storage(tmp_path):
    with pytest.raises(ProfileStoreError):
        FileSystemProfileStore(tmp_path, retention_enabled=True)


def test_work_profile_is_private_and_removed_with_the_work(tmp_path):
    store = FileSystemProfileStore(tmp_path)
    d = store.work_dir(10, 1, 3)
    (d / "Cookies").write_bytes(b"session")
    store.work_dir(11, 1, 3)
    assert oct(os.stat(d).st_mode & 0o777) == "0o700"
    assert store.list_work() == [10, 11]
    assert store.release_work_resources(10) is Tri.YES
    assert not d.exists() and store.list_work() == [11]
    assert store.release_work_resources(10) is Tri.YES       # idempotent


def test_purge_only_named_generation(tmp_path):
    store = FileSystemProfileStore(tmp_path, retention_enabled=True, encrypted_at_rest=True)
    store.work_dir(10, 1, 3)
    store.retain(10, 1, 3, creation_task_id=10)
    store.work_dir(20, 1, 4)
    store.retain(20, 1, 4, creation_task_id=20)
    store.work_dir(30, 2, 3)
    store.retain(30, 2, 3, creation_task_id=30)
    assert store.list_retained(1) == [(1, 3, 10), (1, 4, 20)]
    assert store.purge(1, 3, creation_task_id=999) is Tri.YES and store.exists(1, 3)   # other generation kept
    assert store.purge(1, 3, creation_task_id=10) is Tri.YES and not store.exists(1, 3)
    assert store.purge(1, None, None) is Tri.YES and store.list_retained(1) == []
    assert store.list_retained() == [(2, 3, 30)]                                         # other account untouched


def test_purge_removes_leftovers_even_when_retention_disabled(tmp_path):
    on = FileSystemProfileStore(tmp_path, retention_enabled=True, encrypted_at_rest=True)
    on.work_dir(10, 1, 3)
    on.retain(10, 1, 3, creation_task_id=10)
    off = FileSystemProfileStore(tmp_path)
    assert off.exists(1, 3) is False
    assert off.purge(1, None, None) is Tri.YES
    assert not (tmp_path / "retained" / "a1-p3").exists()


def test_deletion_never_follows_symlinks_out_of_root(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "keep.txt").write_text("must survive")
    store = FileSystemProfileStore(tmp_path / "root")
    os.symlink(outside, tmp_path / "root" / "work" / "w99")
    assert store.release_work_resources(99) is Tri.YES
    assert (outside / "keep.txt").read_text() == "must survive"
    os.symlink(outside, tmp_path / "root" / "retained" / "a1-p3")
    store.purge(1, None, None)
    assert (outside / "keep.txt").exists()
