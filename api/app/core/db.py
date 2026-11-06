from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

from fastapi import Depends
from psycopg import Connection
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .config import settings

pool = ConnectionPool(settings.database_url, min_size=1, max_size=10, open=False, check=ConnectionPool.check_connection, kwargs={"row_factory": dict_row})


def get_db() -> Iterator[Connection]:
    """Một connection cho mỗi request. Router tự `db.commit()`; chưa commit thì bị rollback khi trả về pool."""
    c = pool.getconn()
    try:
        yield c
    finally:
        c.rollback()
        pool.putconn(c)


Db = Annotated[Connection, Depends(get_db)]


def set_fields(db: Connection, table: str, row_id, fields: dict) -> None:
    """UPDATE <table> SET <fields> WHERE id = row_id. Tên cột lấy từ schema pydantic của chính mình, không từ input thô."""
    if fields:
        db.execute(f"UPDATE {table} SET {', '.join(f'{k} = %({k})s' for k in fields)} WHERE id = %(_id)s", {**fields, "_id": row_id})


@contextmanager
def job_session() -> Iterator[Connection]:
    """Cho job nền / khởi động: tự mở connection, tự commit khi thoát không lỗi."""
    with pool.connection() as c:
        yield c
