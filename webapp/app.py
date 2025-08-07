import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware

from src.exceptions import ClientException, ServerException
from webapp.container import ApplicationContainer, create_container
from webapp.dto import ErrorResponseDTO
from webapp.routers import chat

logger = logging.getLogger(__name__)


def create_app(container: Optional[ApplicationContainer] = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # set up
        logger.info("Setting up application")
        yield
        # tear down
        logger.info("Tearing down application")

    app = FastAPI(
        title="Stock Calculator Bot",
        lifespan=lifespan,
        generate_unique_id_function=lambda route: route.name,
        responses={
            400: {"model": ErrorResponseDTO},
            500: {"model": ErrorResponseDTO},
        },
    )

    app.include_router(chat.router, tags=["chat"])

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_middleware(
        GZipMiddleware,
        minimum_size=1000,
    )

    @app.exception_handler(ClientException)
    def client_exception_handler(request: Request, exc: ClientException):
        logger.error(f"Client exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=400,
            content={
                "message": exc.message,
                "code": exc.__class__.__name__,
            },
        )

    @app.exception_handler(ServerException)
    async def server_exception_handler(request: Request, exc: ServerException):
        logger.error(f"Server exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "message": exc.message,
                "code": exc.__class__.__name__,
            },
        )

    app.container = container or create_container()  # type: ignore
    return app
