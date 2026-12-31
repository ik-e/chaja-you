"""Mule reference choice coverage, without network access or write admission."""
from copy import deepcopy
from uuid import uuid4

import pytest

from app.adapters.platform_seed import load_seeds
from app.ports.types import Purpose
from app.services.preparation.conversion import ConversionRequest
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import ReferenceSnapshot, SupportFacts

SEED = next(seed for seed in load_seeds() if seed.key == "mule")
RULES = next(rule for rule in candidate_rule_sets() if rule.platform_key == SEED.homepage_url)


def category_labels(reference):
    for page in reference["pages"]:
        if page["page_url"] == SEED.homepage_url + "/bbs/info/lesson?v=w":
            for item in page["items"]:
                if item["locator"].get("fixed") == "css=#input-category":
                    for constraint in item["actions"][0]["constraints"]:
                        if constraint["kind"] == "value_choices":
                            return constraint["value"]["values"]
    raise AssertionError("category choices missing from reference")


CHOICES = tuple(choice["label"] for choice in category_labels(SEED.reference))


def convert(*, subject=None, keywords=None, title="Test", description="Lesson", reference=None):
    reference = reference or SEED.reference
    lesson = {"title": title, "description": description}
    if subject is not None:
        lesson["subject"] = subject
    if keywords is not None:
        lesson["keywords"] = keywords
    request = ConversionRequest(
        account_id=1,
        lesson_id=uuid4(),
        purpose=Purpose.CREATE,
        latest={"lesson": lesson, "profile": {}},
        materials=[],
        snapshot=ReferenceSnapshot(
            platform_id=1,
            row_id=1,
            version=reference["version"],
            digest="offline-fixture",
            reference=reference,
            homepage_url=SEED.homepage_url,
        ),
        support=SupportFacts("supported", None),  # exercise conversion only
    )
    result = ConversionEngine(StaticRules([RULES])).convert(request)
    return next(item for item in result.items if item["field_id"] == "MULE-P04-F01")


@pytest.mark.parametrize("label", CHOICES)
def test_every_observed_category_can_be_selected_exactly(label):
    assert len(CHOICES) == len(set(CHOICES)) == 9
    item = convert(subject=label)
    assert item["status"] == "READY", item
    assert item["value"] == label


def test_other_category_requires_explicit_choice_and_never_guesses():
    other = "\uadf8\uc678"
    assert convert(keywords=[other])["value"] == other
    assert convert(title="Unclassified training")["status"] != "READY"
    assert convert(subject="\ub7a9")["status"] != "READY"  # no observed standalone rap choice
    assert convert(title=other + " notes")["status"] != "READY"
    # An explicit keyword that contradicts other positive category evidence is ambiguous.
    assert convert(keywords=[other, "guitar"])["status"] != "READY"
    # Explicit subject is authoritative rather than incidental search terms.
    assert convert(subject=other, keywords=["guitar"])["value"] == other


def test_removed_reference_choice_is_not_returned_ready():
    reference = deepcopy(SEED.reference)
    other = "\uadf8\uc678"
    choices = category_labels(reference)
    choices[:] = [choice for choice in choices if choice["label"] != other]
    assert convert(subject=other, reference=reference)["status"] != "READY"
