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
    limit = settings.otp_max_per_hour if purpose == "reset" else settings.otp_verify_max_per_hour
    if recent["cooling"] or recent["hour"] >= limit:
        return None
    db.execute("UPDATE email_otps SET used_at = now() WHERE user_id = %s AND purpose = %s AND used_at IS NULL", (user_id, purpose))
    code = f"{secrets.randbelow(10**6):06d}"
    db.execute(
        """INSERT INTO email_otps (user_id, purpose, code_hash, expires_at)
           VALUES (%s, %s, crypt(%s, gen_salt('bf')), now() + make_interval(mins => %s))""",
        (user_id, purpose, code, settings.otp_ttl_minutes))
    return code


def check(db: Connection, user_id, purpose: str, code: str, consume: bool = True) -> bool:
    """Đúng thì đánh dấu đã dùng (trừ khi `consume=False`: chỉ kiểm tra). Sai thì tăng số lần thử; quá giới hạn thì mã bị huỷ. Router phải commit cả khi trả False."""
    o = db.execute(
        """SELECT id, code_hash = crypt(%s, code_hash) AS ok FROM email_otps
           WHERE user_id = %s AND purpose = %s AND used_at IS NULL AND expires_at > now() AND attempts < %s
           ORDER BY created_at DESC LIMIT 1 FOR UPDATE""", (code, user_id, purpose, settings.otp_max_attempts)).fetchone()
    if not o:
        return False
    if o["ok"]:
        if consume:
            db.execute("UPDATE email_otps SET used_at = now() WHERE id = %s", (o["id"],))
        return True
    db.execute("UPDATE email_otps SET attempts = attempts + 1 WHERE id = %s", (o["id"],))
    return False


INTRO = {"verify": "Dùng mã dưới đây để xác minh email và hoàn tất đăng ký.",
         "reset": "Dùng mã dưới đây để đặt lại mật khẩu của bạn."}

# Bảng + CSS inline để hiển thị đúng trên Gmail, Outlook, Apple Mail; ảnh brandname lấy từ web Core (web/public/mail).
_HTML = """<div style="margin:0;padding:24px 12px;background:#f4f4f5;font-family:Arial,Helvetica,sans-serif">
<table role="presentation" width="100%" style="max-width:440px;margin:0 auto;background:#fff;border:1px solid #e4e4e7;border-radius:8px">
<tr><td style="padding:28px 28px 8px">
<img src="{assets}/brandname.png" width="112" alt="MAOX" style="display:block;border:0;height:auto"></td></tr>
<tr><td style="padding:16px 28px 0;font-size:20px;font-weight:700;color:#111">{title}</td></tr>
<tr><td style="padding:8px 28px 0;font-size:15px;line-height:22px;color:#52525b">{intro}</td></tr>
<tr><td style="padding:20px 28px"><div style="background:#f4f4f5;border-radius:6px;padding:16px;text-align:center;font-size:32px;font-weight:700;letter-spacing:8px;color:#111;font-family:Consolas,Menlo,monospace">{code}</div></td></tr>
<tr><td style="padding:0 28px 28px;font-size:13px;line-height:20px;color:#71717a">Mã có hiệu lực trong {ttl} phút và chỉ dùng được một lần.<br>Nếu bạn không yêu cầu, hãy bỏ qua email này và không chia sẻ mã cho ai.</td></tr>
</table></div>"""


def send(email: str, purpose: str, code: str) -> None:
    ttl = settings.otp_ttl_minutes
    html = _HTML.format(title=SUBJECT[purpose], intro=INTRO[purpose], code=code, ttl=ttl, assets=settings.mail_assets_url)
    mail.send(email, SUBJECT[purpose], f"Mã của bạn: {code}\nCó hiệu lực trong {ttl} phút.", html)
