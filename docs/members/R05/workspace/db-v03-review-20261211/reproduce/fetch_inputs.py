import hashlib
import urllib.request
from pathlib import Path

folder = Path(__file__).parent / "input"
folder.mkdir(exist_ok=True)
targets = [
  [
    "db-operations-review-v03.json",
    "https://raw.githubusercontent.com/ik-e/chaja-you/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json",
    "c8814c8a2a124e06efe07b0a0003f976b68fb8a6bae1b65e5ce6dbba2e730be1"
  ],
  [
    "db-physical-review-v02.sql",
    "https://raw.githubusercontent.com/ik-e/chaja-you/98c3bb826e03b1f5cadf974bdab3211657a90350/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-physical-review-v02.sql",
    "09066dd0c35882d56d60a5d114c818caa9681148cb125888aef0f8f0f569832e"
  ]
]

for name, url, expected in targets:
    with urllib.request.urlopen(url, timeout=30) as response:
        data = response.read()
    assert hashlib.sha256(data).hexdigest() == expected, name
    (folder / name).write_bytes(data)
    print(name, expected)

