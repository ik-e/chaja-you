"""R05 FileSystemProfileStore: one profile per user and platform (R01 2026-12-21), generation-scoped purge,
exclusive use, safe deletion."""
import os
import threading
import time

import pytest

from app.adapters.profile_store import FileSystemProfileStore, ProfileBusy, ProfileMissing
from app.ports.external import ProfileStore, Tri


def test_protocol(tmp_path):
    assert isinstance(FileSystemProfileStore(tmp_path), ProfileStore)


def test_profile_per_user_and_platform_with_generation(tmp_path):
    store = FileSystemProfileStore(tmp_path)
    d = store.profile_dir(1, 3, creation_task_id=10)
    assert d.is_dir()
    if os.name == "posix":                                              # Windows has no POSIX mode bits
        assert oct(os.stat(d).st_mode & 0o777) == "0o700"
    assert store.profile_dir(1, 3, creation_task_id=99) == d          # same user+platform: same profile
    store.profile_dir(1, 4, creation_task_id=20)
    store.profile_dir(2, 3)
    assert store.exists(1, 3) and not store.exists(5, 3)
    assert store.list_retained() == [(1, 3, 10), (1, 4, 20), (2, 3, None)]   # generation fixed at creation
    assert store.list_retained(2) == [(2, 3, None)]


def test_existing_profile_lookup_never_creates_a_missing_generation(tmp_path):
    store = FileSystemProfileStore(tmp_path)
    with pytest.raises(ProfileMissing):
        store.profile_dir_existing(7, 9)
    assert not store.exists(7, 9)
    assert store.list_retained() == []

    path = store.profile_dir(7, 9, creation_task_id=12)
    assert store.profile_dir_existing(7, 9) == path


def test_work_end_keeps_the_users_profile(tmp_path):
    store = FileSystemProfileStore(tmp_path)
    (store.profile_dir(1, 3, creation_task_id=10) / "Cookies").write_bytes(b"session")
    assert store.release_work_resources(10) is Tri.YES
    assert store.exists(1, 3)


def test_purge_only_named_generation(tmp_path):
    store = FileSystemProfileStore(tmp_path)
    store.profile_dir(1, 3, creation_task_id=10)
    store.profile_dir(1, 4, creation_task_id=20)
    store.profile_dir(2, 3, creation_task_id=30)
    assert store.purge(1, 3, creation_task_id=999) is Tri.YES and store.exists(1, 3)   # other generation kept
    assert store.purge(1, 3, creation_task_id=10) is Tri.YES and not store.exists(1, 3)
    assert not (tmp_path / "profiles" / "a1-p3.json").exists()
    assert store.purge(1, None, None) is Tri.YES and store.list_retained(1) == []
    assert store.list_retained() == [(2, 3, 30)]                                         # other account untouched
    store.profile_dir(1, 3, creation_task_id=40)                                         # fresh generation after purge
    assert store.list_retained(1) == [(1, 3, 40)]


def test_one_user_of_a_profile_at_a_time(tmp_path):
    store = FileSystemProfileStore(tmp_path, lock_wait_s=0.3)
    order = []

    def holder():
        with store.using(1, 3):
            order.append("held")
            time.sleep(0.6)
        order.append("released")

    t = threading.Thread(target=holder)
    t.start()
    time.sleep(0.1)
    with pytest.raises(ProfileBusy):
        with store.using(1, 3):
            pass
    with store.using(1, 4):                       # a different platform profile is independent
        order.append("other profile")
    t.join()
    with store.using(1, 3):
        order.append("after release")
    assert order == ["held", "other profile", "released", "after release"]


def test_purge_waits_for_the_running_browser(tmp_path):
    store = FileSystemProfileStore(tmp_path, lock_wait_s=0.2)
    store.profile_dir(1, 3, creation_task_id=10)
    with store.using(1, 3):
        with pytest.raises(ProfileBusy):
            store.purge(1, 3, None)
    assert store.exists(1, 3) and store.purge(1, 3, None) is Tri.YES


def test_deletion_never_follows_symlinks_out_of_root(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "keep.txt").write_text("must survive")
    store = FileSystemProfileStore(tmp_path / "root")
    try:
        os.symlink(outside, tmp_path / "root" / "profiles" / "a1-p3", target_is_directory=True)
    except OSError:                                                     # Windows without symlink privilege
        pytest.skip("creating symlinks is not permitted here")
    assert store.exists(1, 3) is False
    store.purge(1, None, None)
    assert (outside / "keep.txt").read_text() == "must survive"
