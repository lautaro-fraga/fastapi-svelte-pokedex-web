from fastapi import FastAPI

from core.lifespan import lifespan
from core.middleware import register_middleware
from routes.api_router import api_router


def create_app() -> FastAPI:
    app = FastAPI(title="Pokédex API", lifespan=lifespan)
    register_middleware(app)
    app.include_router(api_router)
    return app


app = create_app()
