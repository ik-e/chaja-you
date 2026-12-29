"""Check explicit document dependencies; never generate documents."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs/design/implementation-guide"
MANIFEST = GUIDE / "document-links.json"

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()

def check(data):
    errors = []
    seen = set()
    for doc in data["documents"]:
        path = doc["path"]
        if path in seen or not doc["sources"]:
            errors.append(f"Duplicate or empty dependencies: {path}")
        seen.add(path)
        for row in [doc, *doc["sources"]]:
            p = row["path"]
            try:
                if row.get("revision"):
                    actual = git("rev-parse", f'{row["revision"]}:{p}')
                    if git("cat-file", "-t", actual) != "blob":
                        raise ValueError("not a file")
                else:
                    target = (ROOT / p).resolve()
                    if not target.is_relative_to(ROOT) or not target.is_file():
                        raise ValueError("missing or invalid path")
                    actual = git("hash-object", str(target))
                if actual != row["blob"]:
                    errors.append(f"{path}: changed {p}; review and update document-links.json")
            except (OSError, ValueError, subprocess.CalledProcessError) as exc:
                errors.append(f"{path}: unresolved {p}: {exc}")
    expected = {p.relative_to(ROOT).as_posix() for p in GUIDE.glob("*.md") if p.name != "README.md"}
    expected.update(["CURRENT.md","PROJECT.md","EVAL.md","docs/artifacts/tasks/README.md","docs/submissions/README.md","docs/review/README.md"])
    if seen != expected:
        errors.append(f"Unregistered or removed documents: {sorted(seen ^ expected)}")
    return errors

if __name__ == "__main__":
    errors = check(json.loads(MANIFEST.read_text(encoding="utf-8")))
    if errors:
        raise SystemExit("\n".join(errors))
    print("Document dependencies current; semantic review is separate.")
