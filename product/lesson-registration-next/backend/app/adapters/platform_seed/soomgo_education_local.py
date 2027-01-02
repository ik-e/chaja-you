"""Operator-invoked, local-only Soomgo education candidate Reference append.

No user data, service records or deployed release pins are modified. Existing
V6 references stay immutable. Only run with the exact local workbench flag.
"""
from app.ports.outcome import CommitOutcome
from app.services.operations.digest import canonical_digest
from app.services.reference.service import local_soomgo_education_validation_enabled


def append_local_education_reference(factory, env, origins):
    if not local_soomgo_education_validation_enabled(env, origins):
        raise ValueError("local education candidate not enabled")
    from app.adapters.browser.soomgo_quote import load_active_quote_reference, load_local_education_reference

    prior = load_active_quote_reference()
    candidate = load_local_education_reference()
    url = "https://soomgo.com"
    with factory() as uow:
        uow.lock_scope("reference:" + url)
        rows = uow.platforms.list_group(url)
        if not rows:
            raise ValueError("local Soomgo reference anchor missing")
        prior_seen = False
        exact = False
        for row in rows:
            reference = row.reference
            if reference is None:
                continue
            version = reference.get("version")
            if type(version) is not int or version > candidate["version"] or version < 1:
                raise ValueError("unexpected local Soomgo reference generation")
            if version == prior["version"]:
                if canonical_digest(reference) != canonical_digest(prior):
                    raise ValueError("existing V6 reference mismatched")
                prior_seen = True
            if version == candidate["version"]:
                if reference != candidate:
                    raise ValueError("candidate version already conflicts")
                exact = True
        if not prior_seen:
            raise ValueError("verified V6 basis missing")
        if exact:
            return "unchanged"
        row = uow.platforms.insert_reference_version(min(r.id for r in rows), url, "숨고", candidate)
        if row is None or row.reference != candidate:
            raise RuntimeError("candidate reference append not confirmed")
        if uow.commit() is not CommitOutcome.COMMITTED:
            raise RuntimeError("candidate reference append commit uncertain")
        return "inserted"
