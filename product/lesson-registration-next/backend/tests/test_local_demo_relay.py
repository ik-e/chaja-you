from types import SimpleNamespace
import re
import secrets

from fastapi import FastAPI, HTTPException, Request
from fastapi.testclient import TestClient
import pytest
from starlette.websockets import WebSocketDisconnect

from app.adapters.browser.local_demo import LocalDemoRelay, configured_owner, PROTOCOL, DEVICE_PROTOCOL
from app.adapters.browser.viewer import parse_input, VIEWER_KEYS
from app.adapters.browser.viewer_http import _PAGE

ORIGIN = "https://demo-test.cloudfront.net"
OWNER = "synthetic-owner"
OTHER = "synthetic-other"
HEADERS = {"Origin": ORIGIN, "X-Test-CSRF": "ok", "Cookie": "session=" + OWNER}
JPEG = b"\xff\xd8fixture-frame\xff\xd9"


@pytest.fixture
def wired():
    active = {OWNER: 1, OTHER: 2}
    def auth(cookie): return active.get(cookie)
    def csrf(request: Request):
        if request.headers.get("origin") != ORIGIN or request.headers.get("x-test-csrf") != "ok":
            raise HTTPException(403)
        return SimpleNamespace(account=SimpleNamespace(id=auth(request.cookies.get("session"))))
    app = FastAPI()
    relay = LocalDemoRelay(1, ORIGIN, auth, csrf_dependency=csrf,
                          page_template=_PAGE, parse_event=parse_input, keys=VIEWER_KEYS)
    relay.install(app)
    with TestClient(app, base_url=ORIGIN) as client:
        yield client, relay, active


def pair(client):
    r = client.post("/viewer/local-demo/pair", headers=HEADERS)
    assert r.status_code == 200 and r.headers["cache-control"] == "no-store"
    v = r.json()
    assert v["mode"] == "local_synthetic_demo" and v["pairing_permit"] not in v["viewer_path"]
    return v


def page(client, p):
    r = client.get(p["viewer_path"], headers=HEADERS)
    assert r.status_code == 200 and "LOCAL MOCK DEMO" in r.text
    return re.search(r'const PERMIT = "([A-Za-z0-9_-]{43})"', r.text).group(1)


def denied(client, path, protocols, headers):
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect(path, subprotocols=protocols, headers=dict(headers)):
            pytest.fail("unexpected accept")


def test_disabled_and_development_identity():
    assert configured_owner({}, ()) is None
    assert configured_owner({"CHAJAYOU_DEV_LOCAL_DEMO_ENABLED":"false"},()) is None
    with pytest.raises(ValueError):
        configured_owner({"CHAJAYOU_DEV_LOCAL_DEMO_ENABLED":"true","CHAJAYOU_DEPLOYMENT_ENV":"production"}, ())
    env = {"CHAJAYOU_DEV_LOCAL_DEMO_ENABLED":"true","CHAJAYOU_DEPLOYMENT_ENV":"development",
           "CHAJAYOU_DEV_QA_ENABLED":"true","CHAJAYOU_DEV_QA_ORIGIN":ORIGIN,
           "PUBLIC_ORIGIN":ORIGIN,"DEV_QA_CELL_NAME":"DevCell01","CHAJAYOU_DEV_LOCAL_DEMO_OWNER_ID":"1"}
    assert configured_owner(env,(ORIGIN,)) == 1
    with pytest.raises(ValueError): configured_owner(env,(ORIGIN,"https://other.example"))
    with pytest.raises(ValueError): configured_owner({**env,"CHAJAYOU_DEV_LOCAL_DEMO_OWNER_ID":""},(ORIGIN,))


def test_pair_requires_csrf_and_owner(wired):
    c,_,_=wired
    assert c.get("/viewer/local-demo/control",headers={"Cookie":"session="+OTHER}).status_code==404
    assert "연결 준비" in c.get("/viewer/local-demo/control",headers=HEADERS).text
    assert c.post("/viewer/local-demo/pair",headers={"Cookie":"session="+OWNER}).status_code==403
    assert c.post("/viewer/local-demo/pair",headers={**HEADERS,"Cookie":"session="+OTHER}).status_code==404
    p=pair(c)
    assert c.post("/viewer/local-demo/pair",headers=HEADERS).status_code==409
    assert c.get(p["viewer_path"],headers={"Cookie":"session="+OTHER}).status_code==404
    assert c.post(p["viewer_path"]+"/revoke",headers={**HEADERS,"Cookie":"session="+OTHER}).status_code==404
    assert c.post(p["viewer_path"]+"/revoke",headers=HEADERS).status_code==204
    assert c.get(p["viewer_path"],headers=HEADERS).status_code==404


def test_relay_input_reconnect_and_isolation(wired):
    c,relay,_=wired
    p=pair(c); path=p["viewer_path"]; token=p["pairing_permit"]
    grant=page(c,p)
    denied(c,path+"/device",[DEVICE_PROTOCOL,secrets.token_urlsafe(32)],{})
    denied(c,path+"/stream",[PROTOCOL,grant],HEADERS)  # no worker
    with c.websocket_connect(path+"/device",subprotocols=[DEVICE_PROTOCOL,token]) as device:
        assert device.accepted_subprotocol==DEVICE_PROTOCOL
        device.send_bytes(JPEG)
        denied(c,path+"/device",[DEVICE_PROTOCOL,token],{})
        denied(c,path+"/stream",[PROTOCOL,grant],{**HEADERS,"Cookie":"session="+OTHER})
        denied(c,path+"/stream",[PROTOCOL,grant],{**HEADERS,"Origin":"https://untrusted.invalid"})
        with c.websocket_connect(path+"/stream",subprotocols=[PROTOCOL,grant],headers=dict(HEADERS)) as v:
            assert v.receive_bytes()==JPEG
            event={"t":"mouse","a":"down","x":12,"y":13}
            v.send_json(event)
            assert device.receive_json()=={"generation":1,"event":event}
            denied(c,path+"/stream",[PROTOCOL,grant],HEADERS)
            # Wait for the application-side disconnect/reset before TestClient cancels its scope.
            v.send({"type":"websocket.disconnect","code":1000,"reason":""})
            assert v.receive()["type"]=="websocket.close"
        assert device.receive_json()=={"generation":1,"event":{"t":"reset"}}
        denied(c,path+"/stream",[PROTOCOL,grant],HEADERS)
        fresh=page(c,p);assert fresh!=grant
        with c.websocket_connect(path+"/stream",subprotocols=[PROTOCOL,fresh],headers=dict(HEADERS)) as v:
            assert v.receive_bytes()==JPEG
            v.send_json({"t":"mouse","a":"up","x":12,"y":13})
            assert device.receive_json()["generation"]==2
            v.send_json({"t":"navigate","url":"https://example.invalid"})
            assert v.receive()["type"]=="websocket.close"
        assert device.receive_json()=={"generation":2,"event":{"t":"reset"}}
        device.send({"type":"websocket.disconnect","code":1000,"reason":""})
        assert device.receive()["type"]=="websocket.close"
    assert not relay.session.active() and relay.session.frame is None
    assert c.get(path,headers=HEADERS).status_code==404
    denied(c,path+"/device",[DEVICE_PROTOCOL,token],{})


def test_invalid_device_frame_closes(wired):
    c,relay,_=wired; p=pair(c)
    with c.websocket_connect(p["viewer_path"]+"/device",subprotocols=[DEVICE_PROTOCOL,p["pairing_permit"]]) as d:
        d.send_bytes(b"not jpeg")
        assert d.receive()["type"]=="websocket.close"
    assert not relay.session.active()


def test_owner_session_revocation_stops_device(wired):
    c,relay,active=wired; p=pair(c)
    with c.websocket_connect(p["viewer_path"]+"/device",subprotocols=[DEVICE_PROTOCOL,p["pairing_permit"]]) as d:
        active.pop(OWNER)
        assert d.receive()["type"]=="websocket.close"
    assert not relay.session.active()
