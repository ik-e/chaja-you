#!/usr/bin/env python3
"""Create a public, versioned static release with an explicit OAuth client ID."""

from __future__ import annotations

import argparse
import html
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit

_RELEASE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
_CLIENT = re.compile(r"^[A-Za-z0-9._-]+\.apps\.googleusercontent\.com$")


def render(source: Path, output: Path, release_id: str, client_id: str, public_origin: str) -> None:
    if not _RELEASE.fullmatch(release_id) or not _CLIENT.fullmatch(client_id):
        raise ValueError("invalid release or Google OAuth client ID")
    origin = urlsplit(public_origin)
    if origin.scheme != "https" or not origin.hostname or origin.path not in ("", "/") or origin.query or origin.fragment:
        raise ValueError("public origin must be one exact HTTPS origin")
    output.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source / "src", output / "__releases" / release_id / "src", dirs_exist_ok=True)
    for relative, old_prefix in (("index.html", "./src/"), ("login/index.html", "../src/")):
        content = (source / relative).read_text(encoding="utf-8")
        content = content.replace(old_prefix, f"/__releases/{release_id}/src/")
        content = re.sub(
            r'\s*<meta name="deployment-release" content="[^"]*">',
            "",
            content,
            flags=re.I,
        )
        if relative == "login/index.html":
            content = re.sub(
                r'(<meta name="google-client-id" content=")[^"]*(">)',
                lambda match: match.group(1) + html.escape(client_id, quote=True) + match.group(2),
                content,
                count=1,
            )
            if 'name="google-client-id"' not in content or 'apps.googleusercontent.com' not in content:
                raise ValueError("login page does not contain a Google Client ID slot")
        marker = f'  <meta name="deployment-release" content="{html.escape(release_id, quote=True)}">\n'
        content = re.sub(r"(<meta name=\"viewport\"[^>]*>\s*)", r"\1" + marker, content, count=1)
        if "name=\"deployment-release\"" not in content:
            raise ValueError(f"{relative} has no viewport insertion point")
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--release-id", required=True)
    parser.add_argument("--google-client-id", required=True)
    parser.add_argument("--public-origin", required=True)
    args = parser.parse_args()
    render(args.source, args.output, args.release_id, args.google_client_id, args.public_origin)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
