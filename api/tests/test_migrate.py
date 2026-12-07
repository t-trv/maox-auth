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


def test_legacy_db_is_baselined_then_upgraded(client, monkeypatch):
    """DB dựng từ thời schema.sql (chỉ có bản đầu, chưa có schema_migrations): bản đầu chỉ ghi nhận, các bản sau chạy bình thường.
    Chạy trên DB tạm riêng để không làm hỏng DB dùng chung của các test khác."""
    from contextlib import contextmanager

    import psycopg
    from conftest import ADMIN_URL
    from psycopg.rows import dict_row

    legacy = "maox_legacy"
    with psycopg.connect(ADMIN_URL, autocommit=True) as a:
        a.execute(f"DROP DATABASE IF EXISTS {legacy} WITH (FORCE)")
        a.execute(f"CREATE DATABASE {legacy}")
    url = ADMIN_URL.rsplit("/", 1)[0] + "/" + legacy
    files = sorted(m.MIGRATIONS.glob("*.sql"))
    with psycopg.connect(url, autocommit=True) as c:
        c.execute(files[0].read_text())

    @contextmanager
    def scratch():
        with psycopg.connect(url, row_factory=dict_row) as c:
            yield c

    monkeypatch.setattr(m, "job_session", scratch)
    assert m.migrate() == [f.stem for f in files[1:]]
    assert m.migrate() == []
    with psycopg.connect(ADMIN_URL, autocommit=True) as a:
        a.execute(f"DROP DATABASE {legacy} WITH (FORCE)")
