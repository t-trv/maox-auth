"""Maox Auth API. Tài liệu: ../.docs/"""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core import exceptions, keys
from .core.config import settings
from .core.db import Db, job_session, pool
from .core.migrate import migrate
from .core.schemas import HealthOut, JwksOut
from .domains.apps import router as apps
from .domains.apps.bootstrap import ensure_core
from .domains.auth import router as auth
from .domains.entities import router as entities
from .domains.events import router as events
from .domains.manifest import router as manifest
from .domains.my import router as my
from .domains.rbac import router as rbac
from .domains.service_api import router as service_api
from .domains.users import router as users
from .domains.webhooks import router as webhooks
from .domains.webhooks import worker


@asynccontextmanager
async def lifespan(_: FastAPI):
    pool.open(wait=True, timeout=30)
    migrate()
    keys.ensure_key()
    with job_session() as c:
        ensure_core(c)
    task = asyncio.create_task(worker.run())
    yield
    task.cancel()
    pool.close()


app = FastAPI(title="Maox Auth API", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
exceptions.install(app)
for r in (auth, apps, users, webhooks, rbac, entities, events, manifest, service_api, my):
    app.include_router(r.router)


@app.get("/.well-known/jwks.json", response_model=JwksOut)
@app.get("/api/v1/.well-known/jwks.json", response_model=JwksOut)  # qua proxy của web chỉ có /api/*
def jwks():
    """Public key để app service tự verify token (RS256). Không cần đăng nhập."""
    return keys.jwks()


@app.get("/health", response_model=HealthOut)
def health(db: Db):
    db.execute("SELECT 1")
    return {"status": "ok"}
