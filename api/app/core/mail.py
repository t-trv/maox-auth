"""Gửi email qua Resend. Lỗi gửi chỉ ghi log, không làm hỏng request (người dùng có thể xin gửi lại)."""

import logging

import httpx

from .config import settings

log = logging.getLogger("maox.mail")


def send(to: str, subject: str, text: str, html: str | None = None) -> None:
    if not settings.resend_api_key or not settings.mail_from:
        log.warning("Chưa cấu hình Resend, bỏ qua gửi mail tới %s: %s | %s", to, subject, text)
        return
    try:
        r = httpx.post("https://api.resend.com/emails", timeout=10,
                       headers={"Authorization": f"Bearer {settings.resend_api_key}"},
                       json={"from": settings.mail_from, "to": [to], "subject": subject, "text": text,
                             **({"html": html} if html else {})})
        r.raise_for_status()
    except httpx.HTTPError as e:
        log.error("Gửi mail tới %s thất bại: %s", to, e)
