"""OTP email: 6 số ngẫu nhiên an toàn, lưu bản băm, hết hạn, dùng một lần, giới hạn nhập sai và gửi lại. Không commit: router commit."""

import secrets

from psycopg import Connection

from ...core import mail
from ...core.config import settings

SUBJECT = {"verify": "Mã xác minh email", "reset": "Mã đặt lại mật khẩu"}


def issue(db: Connection, user_id, purpose: str) -> str | None:
    """Tạo mã mới (vô hiệu mã cũ). Trả None khi vượt giới hạn gửi lại."""
    recent = db.execute(
        """SELECT count(*) FILTER (WHERE created_at > now() - interval '1 hour') AS hour,
                  count(*) FILTER (WHERE created_at > now() - make_interval(secs => %s)) AS cooling
           FROM email_otps WHERE user_id = %s AND purpose = %s""", (settings.otp_resend_seconds, user_id, purpose)).fetchone()
    if recent["cooling"] or recent["hour"] >= settings.otp_max_per_hour:
        return None
    db.execute("UPDATE email_otps SET used_at = now() WHERE user_id = %s AND purpose = %s AND used_at IS NULL", (user_id, purpose))
    code = f"{secrets.randbelow(10**6):06d}"
    db.execute(
        """INSERT INTO email_otps (user_id, purpose, code_hash, expires_at)
           VALUES (%s, %s, crypt(%s, gen_salt('bf')), now() + make_interval(mins => %s))""",
        (user_id, purpose, code, settings.otp_ttl_minutes))
    return code


def check(db: Connection, user_id, purpose: str, code: str) -> bool:
    """Đúng thì đánh dấu đã dùng. Sai thì tăng số lần thử; quá giới hạn thì mã bị huỷ. Router phải commit cả khi trả False."""
    o = db.execute(
        """SELECT id, code_hash = crypt(%s, code_hash) AS ok FROM email_otps
           WHERE user_id = %s AND purpose = %s AND used_at IS NULL AND expires_at > now() AND attempts < %s
           ORDER BY created_at DESC LIMIT 1 FOR UPDATE""", (code, user_id, purpose, settings.otp_max_attempts)).fetchone()
    if not o:
        return False
    if o["ok"]:
        db.execute("UPDATE email_otps SET used_at = now() WHERE id = %s", (o["id"],))
        return True
    db.execute("UPDATE email_otps SET attempts = attempts + 1 WHERE id = %s", (o["id"],))
    return False


def send(email: str, purpose: str, code: str) -> None:
    """Nội dung tối thiểu: chỉ mã và thời hạn."""
    mail.send(email, SUBJECT[purpose], f"Mã của bạn: {code}\nCó hiệu lực trong {settings.otp_ttl_minutes} phút.")
