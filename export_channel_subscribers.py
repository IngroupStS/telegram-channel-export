#!/usr/bin/env python3
"""Выгрузка участников/подписчиков Telegram-канала или группы в CSV через Telethon.

Запуск:
    uv run python export_channel_subscribers.py 6060748472
    uv run python export_channel_subscribers.py -1006060748472 subscribers.csv

Настройки берутся из .env рядом со скриптом: API_ID, API_HASH, PHONE.
Сессия хранится в session.session (создаётся при первом входе).

Учтите: у broadcast-канала список подписчиков Telegram отдаёт только если
администратору разрешено смотреть участников (can_view_participants).
Иначе будет ошибка CHANNEL_PARTICIPANTS_NOT_AVAILABLE — это ограничение Telegram,
а не скрипта.
"""
import asyncio
import csv
import sys
from os import getenv

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.tl.functions.channels import GetFullChannelRequest
from telethon.tl.types import PeerChannel

load_dotenv()

API_ID = getenv("API_ID")
API_HASH = getenv("API_HASH")
PHONE = getenv("PHONE")


def raw_channel_id(value: str) -> int:
    value = value.strip()
    return int(value[4:]) if value.startswith("-100") else int(value)


async def export(channel_arg: str, out_csv: str) -> int:
    if not API_ID or not API_HASH:
        print("Задайте API_ID и API_HASH в .env", file=sys.stderr)
        return 2

    async with TelegramClient("session", int(API_ID), API_HASH) as client:
        await client.start(phone=PHONE)

        channel_id = raw_channel_id(channel_arg)
        try:
            entity = await client.get_entity(PeerChannel(channel_id))
        except Exception as ex:
            print(f"Канал {-channel_id if channel_id < 10**10 else channel_id} не найден: {ex}", file=sys.stderr)
            return 1

        full = await client(GetFullChannelRequest(entity))
        full_chat = full.full_chat
        total = getattr(full_chat, "participants_count", None)
        print(f"Канал: {entity.title} (count={total}, "
              f"can_view_participants={getattr(full_chat, 'can_view_participants', None)})")

        rows = []
        try:
            async for user in client.iter_participants(entity, limit=None):
                rows.append([user.id, user.username or "", user.first_name or "", user.last_name or ""])
                if len(rows) % 200 == 0:
                    print(f"...{len(rows)}")
        except Exception as ex:
            print(f"Участники недоступны: {type(ex).__name__}: {ex}", file=sys.stderr)
            return 1

        with open(out_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["user_id", "username", "first_name", "last_name"])
            writer.writerows(rows)

        print(f"Выгружено {len(rows)} из {total} в {out_csv}")
        return 0


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else input("ID канала (-100... или 6060748472): ")
    out = sys.argv[2] if len(sys.argv) > 2 else f"subscribers_{raw_channel_id(arg)}.csv"
    raise SystemExit(asyncio.run(export(arg, out)))
