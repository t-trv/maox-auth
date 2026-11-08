"""Migration: các file `db/migrations/NNNN_ten.sql` chạy tăng dần, mỗi file đúng một lần (ghi ở bảng schema_migrations)."""

from pathlib import Path

from .db import job_session

MIGRATIONS = Path(__file__).resolve().parents[2] / "db" / "migrations"
LOCK_ID = 7_310_001  # nhiều instance khởi động cùng lúc thì lần lượt chạy


def migrate() -> list[str]:
    """Chạy các migration chưa áp dụng, trả danh sách đã chạy. Một file lỗi thì rollback file đó và dừng khởi động."""
    files = sorted(MIGRATIONS.glob("*.sql"))
    done: list[str] = []
    with job_session() as c:
        c.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK_ID,))
        c.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version text PRIMARY KEY, applied_at timestamptz NOT NULL DEFAULT now())")
        applied = {r["version"] for r in c.execute("SELECT version FROM schema_migrations").fetchall()}
        if not applied and c.execute("SELECT to_regclass('public.apps') AS t").fetchone()["t"] and files:
            # DB dựng từ thời còn schema.sql: bản đầu đã có sẵn, chỉ ghi nhận
            c.execute("INSERT INTO schema_migrations (version) VALUES (%s)", (files[0].stem,))
            applied = {files[0].stem}
        for f in files:
            if f.stem not in applied:
                c.execute(f.read_text())
                c.execute("INSERT INTO schema_migrations (version) VALUES (%s)", (f.stem,))
                done.append(f.stem)
    return done
