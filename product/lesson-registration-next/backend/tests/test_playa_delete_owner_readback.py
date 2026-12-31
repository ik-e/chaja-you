from app.adapters.browser.board import PLAYA, _bind, _playa_delete_owned_readback
from app.ports.external import ObservationStatus
import pytest

@pytest.mark.parametrize("status, ids, expected", [
    (ObservationStatus.CONFIRMED, ["999"], True),
    (ObservationStatus.CONFIRMED, [], True),
    (ObservationStatus.CONFIRMED, ["314", "999"], False),
    (ObservationStatus.PARTIAL, ["314"], False),
    (ObservationStatus.PARTIAL, ["999"], None),
    (ObservationStatus.AUTH_REQUIRED, [], None),
    (ObservationStatus.UNKNOWN, [], None),
])
def test_playa_delete_owner_readback_requires_complete_list(monkeypatch, status, ids, expected):
    from app.adapters.browser import board_read
    monkeypatch.setattr(board_read, "read_playa_own", lambda page, reference: (
        status, [{"url": _bind(PLAYA.detail, ident)} for ident in ids]))
    assert _playa_delete_owned_readback(object(), {}, _bind(PLAYA.detail, "314")) is expected
