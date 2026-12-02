"""Read owner-maintained reports alongside canonical TASKs; never activate work."""
import argparse
import html
import json
import re
import subprocess
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
OWNERS = tuple(f"R0{i}" for i in range(1, 6))
STATE = "docs/artifacts/state/current.json"
STATES = {"working": "진행 중", "waiting": "대기", "blocked": "막힘",
          "reported_done": "완료 보고", "paused": "보류"}
REPO = "https://github.com/ik-e/chaja-you"
TASK_ID = re.compile(r"TASK-[0-9]{3,}")
EVIDENCE_URL = re.compile(
    r"https://github\.com/ik-e/chaja-you/(?:commit/[0-9a-f]{40}|pull/[0-9]+|blob/[0-9a-f]{40}/[^\s]+|tree/[0-9a-f]{40}/[^\s]+)"
)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def report_path(owner):
    return f"docs/members/{owner}/progress.json"


def text_value(value, label, *, empty=False):
    need(isinstance(value, str) and (empty or bool(value.strip()))
         and len(value) <= 500 and not any(c in value for c in "\r\n\t"),
         f"{label}: use concise one-line text")


def evidence_ref(ref):
    need(isinstance(ref, str) and bool(ref.strip()), "invalid evidence ref")
    if EVIDENCE_URL.fullmatch(ref):
        return
    path = Path(ref)
    need(not path.is_absolute() and ".." not in path.parts and "\\" not in ref
         and (ROOT / path).is_file(), f"invalid/missing local evidence: {ref}")


def validate_report(report, owner, tasks):
    need(isinstance(report, dict) and set(report) == {
        "schema_version", "owner", "reported_on", "origin", "work"
    }, f"{owner}: report fields")
    need(report["schema_version"] == 1 and report["owner"] == owner,
         f"{owner}: report owner/schema mismatch")
    work = report["work"]
    need(isinstance(work, list), f"{owner}: work must be a list")
    if report["reported_on"] is None:
        need(report["origin"] is None and not work, f"{owner}: unreported must be empty")
        return
    stamp = report["reported_on"]
    need(isinstance(stamp, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", stamp),
         f"{owner}: reported_on YYYY-MM-DD")
    need(date.fromisoformat(stamp).isoformat() == stamp, f"{owner}: invalid date")
    text_value(report["origin"], f"{owner}: origin")
    for item in work:
        need(isinstance(item, dict) and set(item) == {
            "task_id", "status", "summary", "next", "blockers", "evidence_refs"
        }, f"{owner}: work fields")
        task = item["task_id"]
        need(task is None or (isinstance(task, str) and task in tasks
             and tasks[task]["owner"] == owner), f"{owner}: report another owner/unknown TASK")
        need(isinstance(item["status"], str) and item["status"] in STATES,
             f"{owner}: report status")
        text_value(item["summary"], "summary")
        text_value(item["next"], "next", empty=True)
        need(isinstance(item["blockers"], list), "blockers must be a list")
        for blocker in item["blockers"]:
            text_value(blocker, "blocker")
        need(isinstance(item["evidence_refs"], list), "evidence_refs must be a list")
        for ref in item["evidence_refs"]:
            evidence_ref(ref)
        if item["status"] == "blocked":
            need(bool(item["blockers"]), "blocked report needs reason")
        if item["status"] == "reported_done":
            need(bool(item["evidence_refs"]), "completion report needs evidence")


def read_context():
    state = load(STATE)
    policy = state["team_progress"]
    need(policy["mode"] == "OWNER_REPORT_ONLY" and tuple(policy["owners"]) == OWNERS
         and policy["record_pattern"] == "docs/members/Rxx/progress.json",
         "team progress policy drift")
    tasks = {}
    for path in sorted((ROOT / "docs/artifacts/tasks").glob("TASK-*.json")):
        if not TASK_ID.fullmatch(path.stem):
            continue
        task = load(path.relative_to(ROOT))
        need(task["id"] == path.stem and task["id"] not in tasks, f"task ID mismatch: {path}")
        tasks[task["id"]] = task
    active = state["active_task_ids"]
    need(isinstance(active, list) and len(set(active)) == len(active)
         and set(active) <= tasks.keys(), "active task IDs invalid")
    for task_id in active:
        task = tasks[task_id]
        need(task["owner"] in OWNERS and task["phase_intent_ref"] == state["active_phase_intent_ref"],
             f"active task owner/phase mismatch: {task_id}")
    return state, tasks


def latest_daily(owner):
    paths = (ROOT / f"docs/members/{owner}/daily").glob("????-??-??.md")
    dates = [p for p in paths if re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.stem)]
    return max(dates).relative_to(ROOT).as_posix() if dates else None


def escape(value):
    return html.escape(str(value)).replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;")


def link(label, path, sha):
    url = path if EVIDENCE_URL.fullmatch(path) else f"{REPO}/blob/{sha}/{quote(path, safe='/')}"
    return f"[{escape(label)}]({url})"


def render(state, tasks, reports, sha):
    active = set(state["active_task_ids"])
    lines = ["## 팀원별 최신 진행 보고", "",
             "공식 배정·TASK 상태와 담당자 보고는 별개이다. 아래 보고는 승인·완료·병합·실제 검증을 자동 판정하지 않는다. 미보고는 미착수라는 뜻이 아니다.",
             "", "| 담당 | 공식 활성 TASK 상태 | 최신 직접 보고 | 진행 항목 | 다음/막힘 | 근거·일일 기록 |",
             "| --- | --- | --- | --- | --- | --- |"]
    for owner, report in reports.items():
        assigned = [link(t, f"docs/artifacts/tasks/{t}.json", sha) + " " + escape(tasks[t]["status"])
                    for t in state["active_task_ids"] if tasks[t]["owner"] == owner]
        report_link = link(report["reported_on"] or "미보고", report_path(owner), sha)
        if report["origin"]:
            report_link += " · " + escape(report["origin"])
        daily = latest_daily(owner)
        daily_link = link(Path(daily).stem + " 일일 기록", daily, sha) if daily else "일일 기록 미기록"
        if not report["work"]:
            lines.append("| " + " | ".join([owner, "<br>".join(assigned) or "없음", report_link,
                         "미보고" if report["reported_on"] is None else "진행 항목 없음",
                         "—", daily_link]) + " |")
        for item in report["work"]:
            task = item["task_id"]
            scope = ("별도 보고(활성 아님)" if task not in active else task)
            if task and task not in active:
                scope = task + " · " + scope
            progress = escape(scope + " · " + STATES[item["status"]] + " · " + item["summary"])
            follow = "다음: " + escape(item["next"] or "미기록") + "<br>막힘: " + escape("; ".join(item["blockers"]) or "보고 없음")
            refs = [link(f"근거 {i}", r, sha) for i, r in enumerate(item["evidence_refs"], 1)]
            lines.append("| " + " | ".join([owner, "<br>".join(assigned) or "없음", report_link,
                         progress, follow, " · ".join([*refs, daily_link])]) + " |")
    lines.extend(["", "기존 일일 기록의 날짜는 파일명 기준이며 내용을 자동으로 완료/진행으로 판정하지 않는다. 담당자 보고는 자신의 파일에 최신값만 유지하고 세부 근거는 기존 TASK·일일 기록·실행 기록에 연결한다."])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", choices=OWNERS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        state, tasks = read_context()
        reports = {}
        for owner in (args.owner,) if args.owner else OWNERS:
            record = load(report_path(owner))
            validate_report(record, owner, tasks)
            reports[owner] = record
        if args.check:
            print(f"{len(reports)} owner progress records valid; reporting does not alter TASK authority")
        else:
            sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
            print(render(state, tasks, reports, sha), end="")
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as err:
        parser.exit(1, f"member status: {err}\n")


if __name__ == "__main__":
    main()
