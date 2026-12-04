"""The Viewer router R05's host composition hands to R03: a screen presents only viewer_grant and generation (the
contract's ViewerGrant has no access id), R03 names the access from the grant, and the access must belong to the
resolved owner before any viewer is attached. A fake runtime records what was attached; no browser is needed."""
import unittest
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from lesson_registration.platforms.kmong.host_ports import _viewer_router_factory

ORIGIN = "http://127.0.0.1:8000"
ACCESS = str(uuid4())


class FakeRuntime:
    def __init__(self):
        self.attached = []

    def attach_viewer(self, grant, access_id, generation, sink):
        self.attached.append((grant, access_id, generation))
        sink({"t": "status", "state": "human", "generation": generation})
        return type("Connection", (), {"receive": lambda self, message: None, "dispose": lambda self: None})()


def build(runtime, **extra):
    async def owner(websocket):
        return "owner-a" if websocket.headers.get("x-mock-owner") == "owner-a" else None

    def authorize(who, access_id, generation):
        return (who, access_id, generation) == ("owner-a", ACCESS, 1)

    make_router = _viewer_router_factory(runtime)
    app = FastAPI()
    app.include_router(make_router(allowed_origin=ORIGIN, resolve_owner=owner, authorize_access=authorize, **extra))
    return TestClient(app, base_url="http://127.0.0.1")


def attach(client, grant, headers=None):
    headers = {"origin": ORIGIN, "x-mock-owner": "owner-a", **(headers or {})}
    with client.websocket_connect("/remote/viewer/ws", headers=headers) as ws:
        ws.send_json({"t": "attach", "grant": grant})
        return ws.receive_json()


class HostViewerRouter(unittest.TestCase):
    GRANT = {"viewer_grant": "g" * 43, "generation": 1}

    def test_a_grant_without_an_access_id_is_resolved_by_the_service(self):
        runtime, seen = FakeRuntime(), []

        def resolve(owner, grant, generation):
            seen.append((owner, grant, generation))
            return ACCESS
        message = attach(build(runtime, resolve_access=resolve), self.GRANT)
        self.assertEqual(message["t"], "status")
        self.assertEqual(seen, [("owner-a", "g" * 43, 1)])
        self.assertEqual(runtime.attached, [("g" * 43, ACCESS, 1)])

    def test_a_grant_that_carries_its_access_id_still_works(self):
        runtime = FakeRuntime()
        self.assertEqual(attach(build(runtime), {**self.GRANT, "access_id": ACCESS})["t"], "status")
        self.assertEqual(runtime.attached, [("g" * 43, ACCESS, 1)])

    def test_nothing_is_attached_when_the_service_names_no_access(self):
        runtime = FakeRuntime()
        with self.assertRaises(WebSocketDisconnect):
            attach(build(runtime, resolve_access=lambda *a: None), self.GRANT)
        self.assertEqual(runtime.attached, [])

    def test_nothing_is_attached_for_an_access_of_another_owner_or_generation(self):
        for resolved, generation in ((str(uuid4()), 1), (ACCESS, 2)):
            runtime = FakeRuntime()
            with self.assertRaises(WebSocketDisconnect):
                attach(build(runtime, resolve_access=lambda *a, r=resolved: r), {**self.GRANT, "generation": generation})
            self.assertEqual(runtime.attached, [], (resolved, generation))

    def test_a_service_that_cannot_resolve_rejects_a_grant_without_an_access_id(self):
        runtime = FakeRuntime()  # an older R03 that passes no resolve_access
        with self.assertRaises(WebSocketDisconnect):
            attach(build(runtime), self.GRANT)
        self.assertEqual(runtime.attached, [])

    def test_owner_and_origin_are_still_required(self):
        runtime = FakeRuntime()
        client = build(runtime, resolve_access=lambda *a: ACCESS)
        with self.assertRaises(WebSocketDisconnect):
            attach(client, self.GRANT, {"x-mock-owner": "owner-b"})
        with self.assertRaises(WebSocketDisconnect):
            attach(client, self.GRANT, {"origin": "http://evil.example"})
        self.assertEqual(runtime.attached, [])


if __name__ == "__main__":
    unittest.main()
