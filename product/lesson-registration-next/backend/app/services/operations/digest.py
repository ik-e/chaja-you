"""Canonical JSON SHA-256 for mutation evidence (Operations V03 'Mutation evidence').

Canonical form: sorted keys, no insignificant whitespace, UTF-8 without escaping, NaN/Infinity rejected.
Digests identify versions; they never reconstruct content.
"""

import hashlib
import json
from typing import Any


def canonical_digest(value: Any) -> str:
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    )
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()
