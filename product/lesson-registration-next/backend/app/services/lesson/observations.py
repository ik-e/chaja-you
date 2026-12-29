"""L02/L03 project durable READ goal facts onto current applied identities."""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from app.ports.types import JsonObject, LessonRow, OperationType
from app.ports.uow import UnitOfWork
from app.services.external import FIELDS, element_is_safe, empty_observation
from app.services.operations.writer import RECORD_VERSION
from app.services.reference.service import group_platforms

_SUMMARY = ("review", "student_requests")


@dataclass
class History:
    fields: dict[str, list[tuple[datetime, int, JsonObject]]] = field(
        default_factory=lambda: defaultdict(list)
    )
    failure: tuple[datetime, int, JsonObject] | None = None

    def add(
        self, body: JsonObject, error: JsonObject | None, timestamp: datetime, record_id: int
    ) -> None:
        for name in FIELDS:
            value = body.get(name)
            if value is None or value["state"] == "unknown":
                continue
            stamp = (
                datetime.fromisoformat(value["observed_at"])
                if "observed_at" in value
                else timestamp
            )
            self.fields[name].append((stamp, record_id, value))
        if error and (self.failure is None or (timestamp, record_id) > self.failure[:2]):
            self.failure = (timestamp, record_id, error)

    def project(self, platform_id: int, url: str, summary: bool) -> JsonObject | None:
        if not self.fields and not self.failure:
            return None
        body = empty_observation()
        for name, entries in self.fields.items():
            entries.sort(key=lambda item: item[:2], reverse=True)
            latest = dict(entries[0][2])
            latest.pop("changed", None)
            if (
                name in _SUMMARY
                and len(entries) > 1
                and latest["state"] == entries[1][2]["state"] == "present"
            ):
                latest["changed"] = latest["value"] != entries[1][2]["value"]
            body[name] = latest
        if summary:
            body = {name: body[name] for name in _SUMMARY}
        if self.failure:
            body.update(error=self.failure[2], attempted_at=self.failure[0].isoformat())
        return {"platform_id": platform_id, "url": url, **body}


def _read_requests(uow: UnitOfWork, account_id: int):
    for action in ("W02", "S06"):
        after = None
        while True:
            batch = uow.operations.list_for_account(
                account_id, OperationType.REQUEST, action, after_id=after
            )
            if not batch:
                break
            yield from batch
            after = max(row.id for row in batch)


def _read_results(uow: UnitOfWork, account_id: int):
    for request in _read_requests(uow, account_id):
        targets = request.data.get("targets")
        if request.version != RECORD_VERSION or not isinstance(targets, list):
            continue
        tasks = uow.operations.find_by_first_ref(request.id, OperationType.TASK, "EXTERNAL_GOAL")
        indexes = [task.data.get("goal_index") for task in tasks]
        for task in tasks:
            index = task.data.get("goal_index")
            if (
                type(index) is not int
                or not 0 <= index < len(targets)
                or indexes.count(index) != 1
                or task.account_id != account_id
                or task.version != request.version
                or task.data.get("operation") != "READ"
                or task.data.get("target") != targets[index]
            ):
                continue
            goal = targets[index]
            ends = uow.operations.find_by_first_ref(task.id, OperationType.END)
            if len(ends) != 1:
                continue
            end = ends[0]
            result = end.data.get("result", {})
            wire = result.get("result")
            if (
                end.account_id != account_id
                or end.version != request.version
                or result.get("goal_index") != index
                or result.get("read_status")
                not in {"confirmed", "not_found", "partial", "blocked", "auth_required", "unknown"}
                or not isinstance(wire, dict)
                or not element_is_safe("ReadResult", wire)
                or wire["platform_id"] != goal.get("platform_id")
                or wire.get("lesson_id") != goal.get("lesson_id")
            ):
                continue
            yield goal, wire, end


def lesson_observations(
    uow: UnitOfWork, account_id: int, lessons: list[LessonRow], *, summary: bool
) -> dict[UUID, list[JsonObject]]:
    if not any(row.applied for row in lessons):
        return {}
    anchors = {
        row.id: group.anchor_id
        for group in group_platforms(uow.platforms.list_all())
        for row in group.rows
    }
    current = {
        row.id: [
            (anchors[item["platform_id"]], item["url"])
            for item in row.applied or []
            if item["platform_id"] in anchors
        ]
        for row in lessons
    }
    keys = {key for applied in current.values() for key in applied}
    histories = {key: History() for key in keys}
    for goal, wire, end in _read_results(uow, account_id):
        goal_url = goal.get("url")
        platform_id = wire["platform_id"]
        if (
            goal_url
            and (platform_id, goal_url) in histories
            and wire.get("error")
            and wire["error"]["code"] != "TARGET_NOT_FOUND"
        ):
            histories[platform_id, goal_url].add({}, wire["error"], end.created_at, end.id)
        for item in wire["items"]:
            url = item["url"]
            history = histories.get((platform_id, url))
            if history is None or (goal_url and url != goal_url):
                continue
            body = item["observation"]
            history.add(body, item.get("error") or body.get("error"), end.created_at, end.id)
    return {
        lesson_id: [
            observation
            for key in applied
            if (observation := histories[key].project(*key, summary)) is not None
        ]
        for lesson_id, applied in current.items()
    }
