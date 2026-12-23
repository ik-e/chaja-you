from app.main import compose_import_projector
from app.ports.external import FieldState, ObservedField
from app.ports.types import ExternalDetail
from app.services.container import Services
from app.services.import_projection import VerifiedDetailImportProjector
from app.services.operations.digest import canonical_digest
from app.services.reference.service import ReferenceSnapshot


def snapshot(platform_id=1):
    reference = {"version": 4, "pages": []}
    return ReferenceSnapshot(platform_id, 12, 4, canonical_digest(reference), reference,
                             "https://platform.invalid")


def test_import_projector_maps_verified_title_and_description_fields():
    projector = VerifiedDetailImportProjector()

    result = projector(ExternalDetail(1, "https://platform.invalid/listing/1"), (
        ObservedField("title", FieldState.PRESENT, "Verified title ", "evidence:title"),
        ObservedField("description", FieldState.PRESENT, "Verified description", "evidence:description"),
        ObservedField("internal_only", FieldState.PRESENT, "Do not import", "evidence:internal"),
    ), snapshot())

    assert result is not None
    assert result.content == {"lesson": {"title": "Verified title ", "description": "Verified description"}}


def test_import_projector_holds_missing_duplicate_unverified_or_malformed_title():
    projector = VerifiedDetailImportProjector()
    detail = ExternalDetail(1, "https://platform.invalid/listing/1")
    cases = [
        (),
        (ObservedField("title", FieldState.UNSUPPORTED),),
        (ObservedField("title", FieldState.ABSENT, None, "evidence:title"),),
        (ObservedField("title", FieldState.PRESENT, "   ", "evidence:title"),),
        (ObservedField("title", FieldState.PRESENT, "Title", None),),
        (ObservedField("title", FieldState.PRESENT, "First", "evidence:1"),
         ObservedField("title", FieldState.PRESENT, "Second", "evidence:2")),
        (ObservedField("title", FieldState.PRESENT, "Title", "evidence:title"),
         ObservedField("description", FieldState.PRESENT, "First", "evidence:1"),
         ObservedField("description", FieldState.PRESENT, "Second", "evidence:2")),
    ]

    assert all(projector(detail, fields, snapshot()) is None for fields in cases)


def test_import_projector_requires_same_reference_platform_and_safe_detail_url():
    projector = VerifiedDetailImportProjector()
    fields = (ObservedField("title", FieldState.PRESENT, "Verified", "evidence:title"),)

    assert projector(ExternalDetail(2, "https://platform.invalid/listing/1"), fields, snapshot()) is None
    assert projector(ExternalDetail(1, "https://platform.invalid/listing/1?token=secret"), fields,
                     snapshot()) is None
    assert projector(ExternalDetail(1, "https://platform.invalid/listing/1"), fields, snapshot(2)) is None


def test_runtime_composition_installs_default_import_projector_without_replacing_explicit_adapter():
    services = Services(uow_factory=lambda: None, google_verifier=None)

    compose_import_projector(services)

    assert isinstance(services.import_projector, VerifiedDetailImportProjector)
    def explicit(*_):
        return None

    services.import_projector = explicit
    compose_import_projector(services)
    assert services.import_projector is explicit
