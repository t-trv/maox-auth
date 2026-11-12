from app.core import migrate as m
from app.core.db import job_session


def versions():
    with job_session() as c:
        return [r["version"] for r in c.execute("SELECT version FROM schema_migrations ORDER BY version").fetchall()]


def test_applied_once_and_idempotent(client):
    first = versions()
    assert first and first[0] == "0001_init"
    assert m.migrate() == []
    assert versions() == first


def test_legacy_db_is_baselined_then_upgraded(client):
    """DB dựng từ thời schema.sql (chưa có schema_migrations, chưa có cột mới): bản đầu chỉ ghi nhận, các bản sau chạy bình thường."""
    with job_session() as c:
        c.execute("DROP TABLE schema_migrations")
        c.execute("ALTER TABLE permissions DROP COLUMN description")
        c.execute("DROP TABLE email_otps")
        c.execute("ALTER TABLE users DROP COLUMN email_unverified")
        c.execute("ALTER TABLE apps DROP COLUMN manifest_version, DROP COLUMN manifest_body, DROP COLUMN manifest_result, DROP COLUMN manifest_at")
    assert m.migrate() == ["0002_permission_description", "0003_manifest_state", "0004_email_otp"]
    assert versions()[:4] == ["0001_init", "0002_permission_description", "0003_manifest_state", "0004_email_otp"]
