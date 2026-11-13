"""Vòng nền: gửi webhook đến hạn và dọn thùng rác quá hạn."""

import asyncio
import logging

from ...core.db import job_session
from ..users import service as users
from . import service

log = logging.getLogger("webhooks")
TICK_SECONDS = 15
PURGE_EVERY_TICKS = 40  # ~10 phút


def _purge() -> None:
    with job_session() as db:
        n = users.purge_expired(db)
    if n:
        log.info("đã xoá vĩnh viễn %s tài khoản quá hạn thùng rác", n)


async def run() -> None:
    tick = 0
    while True:
        try:
            await asyncio.to_thread(service.deliver_due)
            if tick % PURGE_EVERY_TICKS == 0:
                await asyncio.to_thread(_purge)
        except Exception:  # vòng nền không được chết vì một lần lỗi
            log.exception("vòng nền lỗi")
        tick += 1
        await asyncio.sleep(TICK_SECONDS)
