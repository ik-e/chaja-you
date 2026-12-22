"""Create a random ignored bearer token for the optional local Prometheus overlay."""
from pathlib import Path
import secrets


target = Path(__file__).resolve().parents[1] / "monitoring" / "secrets" / "backend_metrics_token"
target.parent.mkdir(parents=True, exist_ok=True)
if not target.exists():
    descriptor = target.open("x", encoding="utf-8")
    with descriptor:
        descriptor.write(secrets.token_urlsafe(48) + "\n")
