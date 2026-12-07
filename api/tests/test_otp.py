from conftest import MAILS, last_code, login, signup, uniq

A = "/api/v1/auth"


def post(client, path, **kw):
    return client.post(f"{A}/{path}", json=kw)


def test_unverified_cannot_login_until_verified(client):
    email, out = signup(client, verify=False)
    assert out["verification_required"] is True
    r = post(client, "login", login=email, password="password123")
    assert r.status_code == 403 and r.json()["detail"]["code"] == "EMAIL_NOT_VERIFIED"
    assert post(client, "verify-email", email=email, code=last_code(email)).status_code == 204
    login(client, email)


def test_mail_content_is_minimal(client):
    email, _ = signup(client, verify=False, name="Nguyễn Văn Tên")
    (to, subject, text), = MAILS
    assert to == email and "Nguyễn" not in text and email not in text
    assert last_code(email).isdigit() and len(last_code(email)) == 6


def test_wrong_code_burns_after_max_attempts_and_code_is_single_use(client):
    email, _ = signup(client, verify=False)
    good = last_code(email)
    bad = "000000" if good != "000000" else "111111"
    for _ in range(5):
        assert post(client, "verify-email", email=email, code=bad).status_code == 400
    assert post(client, "verify-email", email=email, code=good).status_code == 400  # mã đã bị huỷ
    email2, _ = signup(client, verify=False)
    code = last_code(email2)
    assert post(client, "verify-email", email=email2, code=code).status_code == 204
    assert post(client, "verify-email", email=email2, code=code).status_code == 400  # dùng một lần


def test_resend_is_rate_limited_and_uniform(client):
    email, _ = signup(client, verify=False)
    n = len(MAILS)
    assert post(client, "resend-otp", email=email).status_code == 204
    assert len(MAILS) == n  # còn trong thời gian chờ gửi lại
    assert post(client, "resend-otp", email=f"{uniq()}@x.vn").status_code == 204  # email lạ: cùng kết quả
    assert len(MAILS) == n


def test_resend_replaces_old_code(client, monkeypatch):
    from app.core.config import settings
    monkeypatch.setattr(settings, "otp_resend_seconds", 0)
    email, _ = signup(client, verify=False)
    old = last_code(email)
    post(client, "resend-otp", email=email)
    new = last_code(email)
    if old != new:
        assert post(client, "verify-email", email=email, code=old).status_code == 400
    assert post(client, "verify-email", email=email, code=new).status_code == 204


def test_hour_cap_keeps_valid_code(client, monkeypatch):
    """A5: chạm trần gửi lại thì không gửi mã mới, nhưng mã còn hạn vẫn dùng được (không bị vô hiệu)."""
    from app.core.config import settings
    monkeypatch.setattr(settings, "otp_resend_seconds", 0)
    monkeypatch.setattr(settings, "otp_verify_max_per_hour", 2)
    email, _ = signup(client, verify=False)  # mã 1
    post(client, "resend-otp", email=email)  # mã 2, chạm trần
    code = last_code(email)
    n = len(MAILS)
    assert post(client, "resend-otp", email=email).status_code == 204
    assert len(MAILS) == n  # không gửi thêm
    assert post(client, "verify-email", email=email, code=code).status_code == 204  # mã còn hạn vẫn đúng


def test_forgot_and_reset_password(client):
    email, _ = signup(client)
    old = login(client, email)
    assert post(client, "forgot-password", email=email).status_code == 204
    assert post(client, "forgot-password", email=f"{uniq()}@x.vn").status_code == 204  # email lạ: cùng kết quả
    assert len(MAILS) == 2  # mail xác minh + mail đặt lại; email lạ không có mail
    r = post(client, "reset-password", email=email, code=last_code(email), new_password="matkhau-moi-1")
    assert r.status_code == 204
    assert client.get("/api/v1/me", headers=old).status_code == 401  # phiên cũ bị thu hồi
    assert post(client, "login", login=email, password="password123").status_code == 401
    assert post(client, "login", login=email, password="matkhau-moi-1").status_code == 200


def test_reset_with_wrong_code_or_unknown_email(client):
    email, _ = signup(client)
    post(client, "forgot-password", email=email)
    code = last_code(email)
    bad = "000000" if code != "000000" else "111111"
    assert post(client, "reset-password", email=email, code=bad, new_password="matkhau-moi-1").status_code == 400
    assert post(client, "reset-password", email=f"{uniq()}@x.vn", code=bad, new_password="matkhau-moi-1").status_code == 400
    # mã xác minh không dùng được để đặt lại mật khẩu
    email2, _ = signup(client, verify=False)
    assert post(client, "reset-password", email=email2, code=last_code(email2), new_password="matkhau-moi-1").status_code == 400


def test_signup_rejects_mismatched_password_confirm(client):
    base = {"app_code": "maox_core", "email": f"{uniq()}@x.vn", "password": "password123", "org": "Org", "name": "Người Thử"}
    r = client.post("/api/v1/auth/signup", json={**base, "password_confirm": "password124"})
    assert r.status_code == 400 and r.json()["detail"]["code"] == "PASSWORD_MISMATCH", r.text
    assert client.post("/api/v1/auth/signup", json=base).status_code == 422  # thiếu trường nhập lại


def test_check_reset_code_does_not_consume_and_wrong_code_counts(client):
    email, _ = signup(client)
    post(client, "forgot-password", email=email)
    code = last_code(email)
    bad = "000000" if code != "000000" else "111111"
    assert post(client, "check-reset-code", email=email, code=bad).status_code == 400
    assert post(client, "check-reset-code", email=f"{uniq()}@x.vn", code=bad).status_code == 400
    assert post(client, "check-reset-code", email=email, code=code).status_code == 204
    assert post(client, "check-reset-code", email=email, code=code).status_code == 204  # kiểm tra không tiêu mã
    assert post(client, "reset-password", email=email, code=code, new_password="matkhau-moi-1").status_code == 204
    assert post(client, "check-reset-code", email=email, code=code).status_code == 400  # đã dùng
    # mã xác minh đăng ký không qua được bước kiểm mã đặt lại
    email2, _ = signup(client, verify=False)
    assert post(client, "check-reset-code", email=email2, code=last_code(email2)).status_code == 400
