"""Chặn dò mật khẩu (5 lần sai/giờ theo cặp email+IP), giới hạn theo IP thật, giới hạn OTP quên mật khẩu."""

import pytest
from conftest import MAILS, signup, uniq

from app.core.config import settings

BASE = "/api/v1"


def bad_login(client, app_code, email, headers=None, password="sai-mat-khau"):
    return client.post(f"{BASE}/auth/login", headers=headers or {}, json={"app_code": app_code, "login": email, "password": password})


def good_login(client, app_code, email, headers=None):
    return bad_login(client, app_code, email, headers, "password123")


def key_headers(client, owner, code, ip):
    k = client.post(f"{BASE}/apps/{code}/keys", headers=owner, json={"name": "k"}).json()["key"]
    return {"Authorization": f"Bearer {k}", "X-Forwarded-For": ip}


@pytest.fixture
def app_with_user(client, owner, make_app):
    code = make_app()
    email, _ = signup(client, code)
    return code, email


def test_lockout_after_5_wrong_even_for_correct_password(client, app_with_user):
    code, email = app_with_user
    for _ in range(5):
        assert bad_login(client, code, email).status_code == 401
    r = good_login(client, code, email)
    assert r.status_code == 429 and r.json()["detail"]["code"] == "TOO_MANY_ATTEMPTS"
    assert bad_login(client, code, email).status_code == 429


def test_lockout_is_per_email_pair_not_global(client, app_with_user):
    code, email = app_with_user
    other, _ = signup(client, code)
    for _ in range(5):
        bad_login(client, code, email)
    assert good_login(client, code, other).status_code == 200


def test_lockout_counts_unknown_email_the_same_way(client, app_with_user):
    code, _ = app_with_user
    ghost = f"{uniq()}@x.vn"
    codes = [bad_login(client, code, ghost).status_code for _ in range(6)]
    assert codes == [401] * 5 + [429]


def test_success_resets_counter(client, app_with_user):
    code, email = app_with_user
    for _ in range(4):
        bad_login(client, code, email)
    assert good_login(client, code, email).status_code == 200
    for _ in range(4):
        assert bad_login(client, code, email).status_code == 401
    assert good_login(client, code, email).status_code == 200


def test_lockout_is_per_ip_when_backend_sends_real_ip(client, owner, app_with_user):
    code, email = app_with_user
    attacker = key_headers(client, owner, code, "203.0.113.9")
    victim = key_headers(client, owner, code, "198.51.100.7")
    for _ in range(5):
        bad_login(client, code, email, attacker)
    assert good_login(client, code, email, attacker).status_code == 429  # IP kẻ xấu bị khoá
    assert good_login(client, code, email, victim).status_code == 200  # chủ tài khoản ở IP khác vẫn vào được


def test_forwarded_header_ignored_without_valid_key(client, app_with_user):
    code, email = app_with_user
    for i in range(5):
        bad_login(client, code, email, {"X-Forwarded-For": f"10.0.0.{i}"})  # giả IP khác nhau không né được
    assert good_login(client, code, email, {"X-Forwarded-For": "10.9.9.9"}).status_code == 429
    bad_key = {"Authorization": "Bearer mx_live_khongcothat", "X-Forwarded-For": "10.8.8.8"}
    assert good_login(client, code, email, bad_key).status_code == 429


def test_key_of_another_app_is_not_trusted(client, owner, make_app, app_with_user):
    code, email = app_with_user
    other_key = key_headers(client, owner, make_app(), "192.0.2.50")
    for _ in range(5):
        bad_login(client, code, email, other_key)
    assert good_login(client, code, email, {**other_key, "X-Forwarded-For": "192.0.2.77"}).status_code == 429


def test_signup_ip_limit_only_with_real_ip(client, owner, make_app):
    code = make_app()
    h = key_headers(client, owner, code, "203.0.113.20")
    n = settings.ip_max_per_hour
    for _ in range(n):
        assert client.post(f"{BASE}/auth/signup", headers=h, json={"app_code": code, "email": f"{uniq()}@x.vn", "password": "password123", "password_confirm": "password123", "name": "A"}).status_code == 201
    r = client.post(f"{BASE}/auth/signup", headers=h, json={"app_code": code, "email": f"{uniq()}@x.vn", "password": "password123", "password_confirm": "password123", "name": "A"})
    assert r.status_code == 429 and r.json()["detail"]["code"] == "TOO_MANY_REQUESTS"
    h2 = {**h, "X-Forwarded-For": "203.0.113.21"}  # IP khác vẫn đăng ký được
    assert client.post(f"{BASE}/auth/signup", headers=h2, json={"app_code": code, "email": f"{uniq()}@x.vn", "password": "password123", "password_confirm": "password123", "name": "A"}).status_code == 201
    for _ in range(n + 2):  # không có IP thật (không key): không giới hạn theo IP, để cả app dùng chung IP backend không bị chặn
        assert client.post(f"{BASE}/auth/signup", json={"app_code": code, "email": f"{uniq()}@x.vn", "password": "password123", "password_confirm": "password123", "name": "A"}).status_code == 201


def test_forgot_password_per_email_3_per_hour_same_response(client, app_with_user, monkeypatch):
    code, email = app_with_user
    monkeypatch.setattr(settings, "otp_resend_seconds", 0)
    MAILS.clear()
    for _ in range(5):
        assert client.post(f"{BASE}/auth/forgot-password", json={"app_code": code, "email": email}).status_code == 204
    assert len([m for m in MAILS if m[0] == email and "đặt lại" in m[1]]) == 3
    assert client.post(f"{BASE}/auth/forgot-password", json={"app_code": code, "email": f"{uniq()}@x.vn"}).status_code == 204


def test_forgot_password_per_ip_limit_keeps_204(client, owner, app_with_user, monkeypatch):
    code, _ = app_with_user
    monkeypatch.setattr(settings, "otp_resend_seconds", 0)
    h = key_headers(client, owner, code, "203.0.113.30")
    users = [signup(client, code)[0] for _ in range(settings.ip_max_per_hour + 1)]
    MAILS.clear()
    for e in users:
        assert client.post(f"{BASE}/auth/forgot-password", headers=h, json={"app_code": code, "email": e}).status_code == 204
    sent = [m for m in MAILS if "đặt lại" in m[1]]
    assert len(sent) == settings.ip_max_per_hour  # cái thứ 11 bị bỏ nhưng phản hồi vẫn 204


def test_verify_resend_keeps_limit_5(client, app_with_user, monkeypatch):
    code, _ = app_with_user
    monkeypatch.setattr(settings, "otp_resend_seconds", 0)
    email, _ = signup(client, code, verify=False)
    MAILS.clear()
    for _ in range(7):
        client.post(f"{BASE}/auth/resend-otp", json={"app_code": code, "email": email})
    assert len([m for m in MAILS if m[0] == email]) == settings.otp_verify_max_per_hour - 1  # đã tính mail gửi lúc đăng ký


def test_limits_can_be_switched_off_with_zero(client, app_with_user, monkeypatch):
    code, email = app_with_user
    monkeypatch.setattr(settings, "login_max_fail_per_hour", 0)
    for _ in range(8):
        assert bad_login(client, code, email).status_code == 401
    assert good_login(client, code, email).status_code == 200
