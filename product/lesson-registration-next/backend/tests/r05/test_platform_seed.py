"""Initial Platform References: format, link to the reviewed conversion rules, evidence, and loading into V12."""

import json
import re
import threading

import pytest

from app.adapters.platform_seed import (
    KEYS,
    load_evidence,
    load_read_roles,
    load_seeds,
    seed_all,
    seed_platform,
)
from app.adapters.platform_seed.__main__ import main
from app.ports.types import Purpose
from app.services.reference.service import ReferenceService, group_platforms

SEEDS = {seed.key: seed for seed in load_seeds()}


def items(seed):
    return [
        (page["page_url"], item)
        for page in seed.reference["pages"]
        for item in page["items"]
    ]


def locator(item):
    return next(iter(item["locator"].values()))


def test_six_platforms_without_taling():
    assert tuple(SEEDS) == KEYS and len(KEYS) == 6 and "taling" not in KEYS
    assert len({s.homepage_url for s in SEEDS.values()}) == 6
    assert set(load_read_roles()) == {s.homepage_url for s in SEEDS.values()}


@pytest.mark.parametrize("key", KEYS)
def test_reference_follows_the_agreed_v12_schema(key):
    from app.schemas.contract import CONTRACT
    CONTRACT.validate_component("DB_PlatformReference", SEEDS[key].reference)
    assert SEEDS[key].reference["version"] in ({18} if key == "kmong" else {3, 4} if key == "soomgo" else {4} if key == "prompie" else {1, 2, 3} if key in {"hiphople","hiphopplaya"} else {1, 2})


def test_every_reviewed_input_location_is_still_there():
    """Current source of truth, not archived design document paths."""
    from app.services.preparation.platform_rules import candidate_rule_sets
    from app.services.preparation.engine import _reference_input_action
    by_origin = {s.homepage_url:s.reference for s in SEEDS.values()}
    for rules in candidate_rule_sets():
        for rule in rules.rules:
            assert _reference_input_action(by_origin[rules.platform_key],rule.binding,
                package_setting=rule.transform=="kmong_package_setting") is not None, rule.field_id


def test_each_location_has_a_source_and_nothing_more():
    evidence = load_evidence()
    source_pattern = re.compile(
        r"(?:team_dom|team_label|live_\d{8}(?:_r0[1-5](?:_[a-z0-9]+)*)?|"
        r"user_screenshot_\d{8}_r03_confirm)"
    )
    for key, seed in SEEDS.items():
        assert set(evidence[key]) == {
            f"{url} {locator(item)}" for url, item in items(seed)
        }
        assert all(
            source_pattern.fullmatch(source) for source in evidence[key].values()
        )


def test_each_locator_is_written_once_per_page_and_variables_are_patterns():
    for seed in SEEDS.values():
        seen = [(url, locator(item)) for url, item in items(seed)]
        assert len(seen) == len(set(seen))
        assert all(
            ("pattern" in item["locator"]) == ("{" in locator(item))
            for _, item in items(seed)
            if not locator(item).startswith("xpath=")
        )


def test_steps_that_change_the_platform_say_so():
    """The executor may only pass an approved effect; a submit step without one would look harmless."""
    submit = re.compile(
        r"등록하기|제출하기|임시 저장하기|저장하기|글 등록|cmd_reg|bt-save|save-lesson|-submit|dialog=confirm|submit_button$|save-btn"
    )
    opens_a_page = {"text=서비스 등록하기"}
    for key, seed in SEEDS.items():
        effects = {
            a["effect"]["operation"]
            for _, item in items(seed)
            for a in item.get("actions") or []
            if "effect" in a
        }
        assert {"CREATE", "DELETE"} <= effects, key
        for _, item in items(seed):
            if submit.search(locator(item)) and locator(item) not in opens_a_page:
                clicks = [a for a in item.get("actions") or [] if a["type"] == "CLICK"]
                assert clicks and all("effect" in a for a in clicks), (
                    key,
                    locator(item),
                )


def test_no_personal_data_or_real_listing_numbers():
    text = json.dumps([s.reference for s in SEEDS.values()], ensure_ascii=False)
    assert not re.search(r"[\w.]+@[\w-]+\.\w", text) and not re.search(
        r"01[016789]-?\d{3,4}-?\d{4}", text
    )
    numbers = set(re.findall(r"\d{5,}", text.replace("M19.9245 6.41243", "")))
    # category numbers, length limits, a site's own example number, the date of the evidence record
    assert numbers == {
        "27718909",
        "27718910",
        "27718911",
        "27718912",
        "27718913",
        "27718918",
        "27718919",
        "27718920",
        "27718925",
        "27718926",
        "150702",
        "10000",
        "11000",
        "021231234",
        "20261222",
        "20000",
        "99900000",
    }


# ---------------------------------------------------------------- loading into the database
@pytest.fixture
def empty(factory, pg_conninfo):
    import psycopg

    with psycopg.connect(pg_conninfo, autocommit=True) as conn:
        conn.execute(
            "SET session_replication_role = replica; DELETE FROM chajayou.platforms"
        )
        yield factory
        conn.execute("DELETE FROM chajayou.platforms")


def test_loading_adds_reviewed_seed_version_once_and_enables_nothing(empty):
    assert set(seed_all(empty, check_only=True).values()) == {"would_insert"}
    with empty() as uow:
        assert not list(uow.platforms.list_all())
    assert set(seed_all(empty).values()) == {"inserted"}
    assert set(seed_all(empty).values()) == {"unchanged"}
    with empty() as uow:
        rows = list(uow.platforms.list_all())
    assert len(rows) == 6 and not any(r.is_supported for r in rows)
    assert {r.homepage_url: r.reference for r in rows} == {
        s.homepage_url: s.reference for s in SEEDS.values()
    }
    service = ReferenceService(empty)
    for group in group_platforms(rows):
        snapshot, support = service.snapshot(group.anchor_id, Purpose.READ)
        expected = SEEDS[
            next(k for k, s in SEEDS.items() if s.homepage_url == group.homepage_url)
        ].reference["version"]
        assert snapshot.version == expected and support.availability == "unverified"


def test_an_existing_generation_is_never_replaced(empty):
    seed = SEEDS["mule"]
    newer = {
        "version": 2,
        "pages": [{"page_url": "https://www.mule.co.kr/", "items": []}],
    }
    with empty() as uow:
        uow.platforms.insert_reference_version(0, seed.homepage_url, "뮬", newer)
        uow.commit()
    assert seed_platform(empty, seed) == "kept_existing"
    with empty() as uow:
        assert [r.reference for r in uow.platforms.list_group(seed.homepage_url)] == [
            newer
        ]


def test_append_reviewed_version_preserves_the_existing_generation(empty):
    seed = SEEDS["mule"]
    old = {**seed.reference, "version": 1}
    with empty() as uow:
        uow.platforms.insert_reference_version(0, seed.homepage_url, seed.name, old)
        uow.commit()
    assert seed_platform(empty, seed) == "kept_existing"
    assert seed_platform(empty, seed, append_version=True) == "inserted"
    assert seed_platform(empty, seed, append_version=True) == "unchanged"
    with empty() as uow:
        versions = sorted(
            r.reference["version"] for r in uow.platforms.list_group(seed.homepage_url)
        )
    assert versions == [1, 2]


def test_a_platform_without_reference_keeps_its_public_id(empty, pg_conninfo):
    import psycopg

    pytest.importorskip("playwright")  # the browser package imports it
    from app.adapters.browser.reference_profile import read_profiles

    seed = SEEDS["kmong"]
    with psycopg.connect(pg_conninfo, autocommit=True) as conn:
        first = conn.execute(
            "INSERT INTO chajayou.platforms (version, name, homepage_url) VALUES (1, '크몽', %s) RETURNING id",
            (seed.homepage_url,),
        ).fetchone()[0]
    assert seed_platform(empty, seed) == "inserted"
    with empty() as uow:
        (group,) = group_platforms(uow.platforms.list_group(seed.homepage_url))
        profiles = read_profiles(uow.platforms.list_all(), load_read_roles())
    assert (
        group.anchor_id == first
        and group.current.reference["version"] == seed.reference["version"]
    )
    assert list(profiles) == [first] and profiles[first].platform_id == first


def test_two_loads_at_the_same_time_add_one_generation(empty):
    results, start = [], threading.Barrier(2)

    def run():
        start.wait()
        results.append(seed_platform(empty, SEEDS["soomgo"]))

    threads = [threading.Thread(target=run) for _ in range(2)]
    [t.start() for t in threads], [t.join() for t in threads]
    assert sorted(results) == ["inserted", "unchanged"]


def test_loading_waits_for_a_generation_being_saved(empty):
    """R03 saves generations under the scope lock "reference:<homepage_url>"."""
    seed, done = SEEDS["prompie"], threading.Event()
    results = []
    with empty() as uow:
        uow.lock_scope("reference:" + seed.homepage_url)
        thread = threading.Thread(
            target=lambda: (results.append(seed_platform(empty, seed)), done.set())
        )
        thread.start()
        assert not done.wait(0.4)
        uow.platforms.insert_reference_version(
            0, seed.homepage_url, "프람피", {**seed.reference, "version": 2}
        )
        uow.commit()
    thread.join()
    assert results == ["kept_existing"]


def test_references_pass_the_service_safety_rules():
    """R03 checks a stored Reference with these before comparing it or saving the next generation."""
    from app.services.operations.safety import assert_safe_payload, is_safe_business_url

    for seed in SEEDS.values():
        assert_safe_payload(seed.reference)
        assert [
            p["page_url"]
            for p in seed.reference["pages"]
            if not is_safe_business_url(p["page_url"])
        ] == []


def test_command_line(empty, pg_conninfo, monkeypatch, capsys):
    monkeypatch.setenv("DB_DSN", pg_conninfo)
    assert main(["--check"]) == 0 and capsys.readouterr().out.count("would_insert") == 6
    assert main([]) == 0 and capsys.readouterr().out.count("inserted") == 6
    assert main(["--force"]) == 2



def test_reviewed_deployment_reference_append_preserves_real_postgres_history(empty):
    """Disposable PostgreSQL fixture, not the application DB."""
    from pathlib import Path
    from app.adapters.platform_seed import PlatformSeed
    from app.adapters.platform_seed.release_references import (
        append_reviewed_release_references, REVIEWED_RELEASE_PINS,
    )
    from app.services.operations.digest import canonical_digest

    references = Path(__file__).parents[2] / "app/adapters/platform_seed/references"
    for key, path in (("kmong", "kmong-v14.json"), ("prompie", "prompie-v3.json")):
        old = json.loads((references / path).read_text(encoding="utf8"))
        assert seed_platform(empty, PlatformSeed(key, old["name"], old["homepage_url"], old["reference"])) == "inserted"
    assert set(seed_all(empty).values()) <= {"inserted", "kept_existing"}
    with empty() as uow:
        old_rows = list(uow.platforms.list_all())
        old_ids = {r.id: r for r in old_rows}
    assert set(append_reviewed_release_references(empty).values()) == {"inserted", "unchanged"}
    with empty() as uow:
        current_rows = list(uow.platforms.list_all())
        latest = {g.homepage_url: g.current for g in group_platforms(current_rows)}
        assert {r.id: r for r in current_rows if r.id in old_ids} == old_ids
        assert len(current_rows) == len(old_rows) + 3  # KM14->15, PR3->4, SO4->6
        assert all(not r.is_supported for r in current_rows)
        for url, expected in REVIEWED_RELEASE_PINS.items():
            reference = latest[url].reference
            assert (reference["version"], canonical_digest(reference)) == expected
    assert set(append_reviewed_release_references(empty).values()) == {"unchanged"}
