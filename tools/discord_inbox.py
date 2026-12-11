#!/usr/bin/env python3
"""Read new team-channel posts and keep local, per-channel checkpoints."""

import argparse
import json
import os
from pathlib import Path

from discord_reader import channel_list, get, resolve_guild


CHANNELS = ("일반", "협의하자")
STATE = Path(os.environ["LOCALAPPDATA"]) / "chaja-you" / "discord-r03-cursors.json"


def save(cursors):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    staging = STATE.with_suffix(".tmp")
    staging.write_text(json.dumps(cursors), encoding="utf-8")
    staging.replace(STATE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("init")
    actions.add_parser("peek")
    ack = actions.add_parser("ack")
    ack.add_argument("channel", choices=CHANNELS)
    ack.add_argument("message_id", type=int)
    args = parser.parse_args()

    if args.action == "ack":
        cursors = json.loads(STATE.read_text(encoding="utf-8"))
        cursors[args.channel] = max(cursors[args.channel], args.message_id)
        save(cursors)
        return

    guild = resolve_guild("최종프로젝트")
    channels = [c for c in channel_list(guild["id"]) if c["name"] in CHANNELS and c["type"] == 0]
    if guild["name"] != "최종프로젝트" or sorted(c["name"] for c in channels) != sorted(CHANNELS):
        raise SystemExit("대상 서버와 두 채널을 정확히 확인할 수 없습니다.")

    if args.action == "init":
        if not STATE.exists():
            cursors = {}
            for channel in channels:
                page = get(f"/channels/{channel['id']}/messages", limit=1)
                cursors[channel["name"]] = int(page[0]["id"]) if page else 0
            save(cursors)
        print("Discord 체크포인트 준비 완료")
        return

    cursors = json.loads(STATE.read_text(encoding="utf-8"))
    for channel in channels:
        cursor = cursors[channel["name"]]
        path = f"/channels/{channel['id']}/messages"
        query = {"limit": 100, **({"after": cursor} if cursor else {})}
        page = get(path, **query)
        while len(page) == 100 and min(int(m["id"]) for m in page) > cursor:
            # Work from the earliest unread page even after a long pause.
            older = get(path, limit=100, before=min(int(m["id"]) for m in page))
            if not any(int(m["id"]) > cursor for m in older):
                break
            page = older
        for message in sorted(page, key=lambda m: int(m["id"]))[:100]:
            if int(message["id"]) <= cursor:
                continue
            author = message["author"]
            print(json.dumps({"channel": channel["name"], "id": message["id"],
                              "author_id": author["id"], "author": author.get("global_name") or author["username"],
                              "bot": bool(author.get("bot") or message.get("webhook_id")),
                              "text": message.get("content", ""),
                              "attachment_count": len(message.get("attachments", []))}))


if __name__ == "__main__":
    main()
