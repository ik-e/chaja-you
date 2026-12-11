#!/usr/bin/env python3
"""Send an explicitly supplied message to one of the two team channels."""

import argparse
import json
import urllib.error
import urllib.request
from pathlib import Path

from discord_reader import API, channel_list, get, resolve_guild, token


def main() -> None:
    parser = argparse.ArgumentParser(description="chaja-you Reader 봇으로 메시지 전송")
    parser.add_argument("--channel", required=True, choices=("일반", "협의하자"))
    parser.add_argument("--message-file", required=True, type=Path, help="UTF-8 메시지 파일")
    parser.add_argument("--send", action="store_true", help="미리보기 대신 실제 발송")
    parser.add_argument("--mention-user", help="알림을 보낼 담당자의 Discord 사용자 ID 한 개")
    args = parser.parse_args()

    try:
        content = args.message_file.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError):
        parser.error("메시지 파일을 UTF-8로 읽을 수 없습니다.")
    if not 1 <= len(content.encode("utf-16-le")) // 2 <= 2000:
        parser.error("메시지는 1~2000자여야 합니다.")

    guild = resolve_guild("최종프로젝트")
    if guild["name"] != "최종프로젝트":
        raise SystemExit("최종프로젝트 서버와 정확히 일치하는 서버를 찾지 못했습니다.")
    channels = [c for c in channel_list(guild["id"])
                if c["name"] == args.channel and c["type"] == 0]
    if len(channels) != 1:
        raise SystemExit("요청한 텍스트 채널을 하나로 지정할 수 없습니다.")

    mentions = {"parse": []}
    if args.mention_user:
        user_id = args.mention_user
        if not user_id.isascii() or not user_id.isdecimal() or not 17 <= len(user_id) <= 20:
            parser.error("Discord 사용자 ID를 입력하세요.")
        member = get(f"/guilds/{guild['id']}/members/{user_id}")
        if member["user"].get("bot"):
            parser.error("사람 담당자의 사용자 ID를 입력하세요.")
        content = f"<@{user_id}> {content}"
        mentions["users"] = [user_id]
        if len(content.encode("utf-16-le")) // 2 > 2000:
            parser.error("멘션을 포함한 메시지는 2000자 이하여야 합니다.")

    if not args.send:
        print(f"미리보기 | {guild['name']} / #{args.channel}\n{content}")
        return

    channel_id = channels[0]["id"]
    body = {"content": content, "allowed_mentions": mentions}
    request = urllib.request.Request(
        f"{API}/channels/{channel_id}/messages",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": "Bot " + token(), "Content-Type": "application/json",
                 "User-Agent": "DiscordBot (chaja-you-sender, 1.0)"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            message = json.load(response)
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"Discord 전송 요청 실패 (HTTP {exc.code}). 재시도 전 채널을 확인하세요.") from None
    except (OSError, ValueError):
        raise SystemExit("Discord 전송 결과를 확인하지 못했습니다. 재시도 전 채널을 확인하세요.") from None
    print(f"#{args.channel} 발송 완료 | 메시지 ID {message['id']}")


if __name__ == "__main__":
    main()
