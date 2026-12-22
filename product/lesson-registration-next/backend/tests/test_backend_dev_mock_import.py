from app.ports.external import FieldState, ObservedField
from app.ports.types import ExternalDetail
from app.services.operations.digest import canonical_digest
from app.services.reference.service import ReferenceSnapshot
from devtools.mock_server import DemoImportProjector, build_app


SNAPSHOT = ReferenceSnapshot(
    platform_id=1,
    row_id=1,
    version=1,
    digest=canonical_digest({"version": 1, "pages": []}),
    reference={"version": 1, "pages": []},
    homepage_url="https://fake-platform.invalid",
)
TARGET = ExternalDetail(1, "https://fake-platform.invalid/listing/123")


def test_demo_import_projector_maps_only_confirmed_title_from_fake_platform():
    projector = DemoImportProjector()

    result = projector(TARGET, (
        ObservedField("title", FieldState.PRESENT, "Observed title", "fixture:title"),
        ObservedField("private_note", FieldState.PRESENT, "ignore me", "fixture:private"),
    ), SNAPSHOT)

    assert result is not None
    assert result.content == {"lesson": {"title": "Observed title"}}


def test_loopback_demo_composes_the_import_projector():
    app = build_app()

    assert isinstance(app.state.services.import_projector, DemoImportProjector)


def test_demo_import_projector_holds_missing_or_unverified_title():
    projector = DemoImportProjector()
    cases = [
        (),
        (ObservedField("title", FieldState.UNSUPPORTED),),
        (ObservedField("title", FieldState.PRESENT, "Observed title", None),),
        (ObservedField("title", FieldState.PRESENT, "  ", "fixture:title"),),
    ]

    assert all(projector(TARGET, fields, SNAPSHOT) is None for fields in cases)


def test_demo_import_projector_rejects_non_demo_generation_and_target():
    projector = DemoImportProjector()
    title = (ObservedField("title", FieldState.PRESENT, "Observed title", "fixture:title"),)
    other_snapshot = ReferenceSnapshot(2, 2, 1, "digest", {"version": 1, "pages": []},
                                       "https://other.invalid")
    forged_snapshot = ReferenceSnapshot(1, 1, 1, "sha256:forged", SNAPSHOT.reference, SNAPSHOT.homepage_url)

    assert projector(TARGET, title, other_snapshot) is None
    assert projector(TARGET, title, forged_snapshot) is None
    assert projector(ExternalDetail(2, TARGET.url), title, SNAPSHOT) is None
    assert projector(ExternalDetail(1, TARGET.url + "?token=secret"), title, SNAPSHOT) is None
