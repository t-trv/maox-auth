"""Vòng nền: dọn nhật ký quá hạn giữ (`API_AUDIT_RETENTION_DAYS`)."""

import asyncio
import logging

from ...core.db import job_session
from .service import purge_old_audit

log = logging.getLogger("audit")
EVERY_SECONDS = 3600


def _purge() -> None:
    with job_session() as db:
        n = purge_old_audit(db)
    if n:
        log.info("đã xoá %s dòng nhật ký quá hạn", n)


async def run() -> None:
    while True:
        try:
            await asyncio.to_thread(_purge)
        except Exception:  # vòng nền không được chết vì một lần lỗi
            log.exception("dọn nhật ký lỗi")
        await asyncio.sleep(EVERY_SECONDS)
