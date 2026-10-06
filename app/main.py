from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routers.posts import router as posts_router


def create_app(initialize_database: bool = True) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
        if initialize_database:
            init_db()
        yield

    application = FastAPI(title="Blog API", lifespan=lifespan)
    application.include_router(posts_router)
    return application


app = create_app()
