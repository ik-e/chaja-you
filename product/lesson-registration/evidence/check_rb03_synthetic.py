#!/usr/bin/env python3
"""Isolated checker self-test; never exercises real RB-03 or the product."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile

CHECKER = Path(__file__).resolve().parent.parent / "contracts" / "check_rb03.py"
if not CHECKER.exists():
    CHECKER = Path(__file__).resolve().with_name("check_rb03.py")
spec = importlib.util.spec_from_file_location("checker", CHECKER)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        r = Path(tmp)

        def git(*args):
            return subprocess.check_output(["git", "-C", str(r), *args], stderr=subprocess.DEVNULL).decode().strip()

        git("init")
        git("config", "user.email", "test@example.invalid")
        git("config", "user.name", "Synthetic test")
        d = "synthetic/design/"
        (r / d).mkdir(parents=True)
        for n in m.EXPECTED:
            (r / d / n).write_text('print("SYNTHETIC VALIDATOR INVOKED")\n' if n == "validate-v03.py" else "{}\n")
        git("add", ".")
        git("commit", "-m", "synthetic")
        sha = git("rev-parse", "HEAD")
        pins = [{"path": d + n, "ref": sha, "blob": git("rev-parse", sha + ":" + d + n)} for n in sorted(m.EXPECTED)]
        base = {"design": {"review_baseline": "RB-20261202-03", "sha": sha, "path": d, "pins": pins}}
        (r / m.BASELINE).parent.mkdir(parents=True)

        def save():
            (r / m.BASELINE).write_text(json.dumps(base))

        save()
        m.check(r)
        m.check(r, True)
        checks = 2

        def reject(label, change, restore):
            nonlocal checks
            change()
            save()
            try:
                m.check(r)
            except (ValueError, subprocess.CalledProcessError):
                checks += 1
                print("EXPECTED REJECT:", label)
            else:
                raise AssertionError(label)
            finally:
                restore()
                save()

        old_blob = pins[0]["blob"]
        reject("wrong blob", lambda: pins[0].update(blob="0" * 40), lambda: pins[0].update(blob=old_blob))
        item = pins[-1]
        reject("missing pin", lambda: pins.pop(), lambda: pins.append(item))
        old_ref = pins[0]["ref"]
        reject("wrong ref", lambda: pins[0].update(ref="0" * 40), lambda: pins[0].update(ref=old_ref))
        old_base = base["design"]["review_baseline"]
        reject("wrong baseline", lambda: base["design"].update(review_baseline="RB-02"), lambda: base["design"].update(review_baseline=old_base))
        print(f"CHECKER_SYNTHETIC: {checks}/6 PASS; not actual RB03 validation")


if __name__ == "__main__":
    main()
