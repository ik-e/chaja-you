"""Actual A FastAPI app and the B frontend on one isolated loopback origin."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
BACKEND = ROOT / "product" / "lesson-registration-next" / "backend"
FRONTEND = ROOT / "product" / "lesson-registration-next" / "frontend"
sys.path.insert(0, str(BACKEND))

from fastapi import Request
from fastapi.staticfiles import StaticFiles
import importlib.util
fixture_spec = importlib.util.spec_from_file_location("actual_a_runtime_fixture", BACKEND / "tests" / "postman" / "runtime_product_fixture.py")
fixture = importlib.util.module_from_spec(fixture_spec)
fixture_spec.loader.exec_module(fixture)

app = fixture.app


@app.post("/__fixture/signin")
def fixture_signin(request: Request):
    client, csrf, account_id = fixture.harness.sign_in()
    return {"synthetic": True, "account_id": account_id,
            "session": client.cookies.get("session"), "csrf": csrf}


app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=18178, log_level="warning")
