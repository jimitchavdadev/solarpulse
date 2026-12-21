from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.core.database import Base, get_engine, get_session_factory
from app.metrics import router as metrics_router
from app.routers.auth import router as auth_router
from app.routers.monitoring import router as monitoring_router
from app.routers.operations import router as operations_router
from app.seed import seed_demo


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with get_engine().begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    if get_settings().auto_seed_demo:
        async with get_session_factory()() as session:
            await seed_demo(session)
    yield


settings = get_settings()
app = FastAPI(title=settings.app_name, version="1.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next) -> Response:
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


app.include_router(auth_router)
app.include_router(monitoring_router)
app.include_router(operations_router)
app.include_router(metrics_router)
