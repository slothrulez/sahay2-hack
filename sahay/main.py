import hmac
import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator
from uuid import uuid4

from fastapi import FastAPI, Header, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from openai import AsyncOpenAI

from sahay.config import Settings, get_settings
from sahay.logging_config import configure_logging
from sahay.schemas import AnswerRequest, AnswerResponse
from sahay.service import AnswerService

logger = logging.getLogger("sahay.http")


def create_app(
    settings: Settings | None = None,
    openai_client: object | None = None,
) -> FastAPI:
    resolved_settings = settings or get_settings()
    configure_logging(resolved_settings.log_level)

    client = openai_client
    if client is None and resolved_settings.openai_api_key.get_secret_value():
        client = AsyncOpenAI(
            api_key=resolved_settings.openai_api_key.get_secret_value(),
            timeout=resolved_settings.openai_timeout_seconds,
            max_retries=0,
        )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        close = getattr(client, "close", None)
        if close is not None:
            await close()

    app = FastAPI(
        title=resolved_settings.app_name,
        version=resolved_settings.app_version,
        description="OpenAI answer service for a Sarvam-managed multilingual voice agent.",
        docs_url=None if resolved_settings.environment == "production" else "/docs",
        redoc_url=None,
        lifespan=lifespan,
    )
    app.state.settings = resolved_settings
    app.state.answer_service = AnswerService(resolved_settings, client)
    app.state.openai_client = client

    @app.middleware("http")
    async def reject_oversized_body(request: Request, call_next):
        content_length = request.headers.get("content-length")
        if content_length and content_length.isdigit() and int(content_length) > 24000:
            return Response(status_code=413)
        request.state.request_id = uuid4().hex
        return await call_next(request)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_: Request, __: RequestValidationError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": "Invalid request"})

    @app.get("/health/live", tags=["health"])
    async def live() -> dict[str, str]:
        return {"status": "alive"}

    @app.get("/health/ready", tags=["health"])
    async def ready() -> Response:
        if not resolved_settings.is_ready or client is None:
            return Response(status_code=503)
        return Response(status_code=204)

    @app.post(
        "/api/v1/answer",
        response_model=AnswerResponse,
        tags=["voice-tool"],
    )
    async def answer(
        request: Request,
        payload: AnswerRequest,
        authorization: str | None = Header(default=None),
    ) -> AnswerResponse:
        if not resolved_settings.sarvam_tool_token.get_secret_value():
            raise HTTPException(
                status_code=503, detail="Tool authentication is not configured"
            )
        scheme, _, supplied = (authorization or "").partition(" ")
        if scheme.lower() != "bearer" or not supplied or not hmac.compare_digest(
            supplied, resolved_settings.sarvam_tool_token.get_secret_value()
        ):
            raise HTTPException(
                status_code=401,
                detail="Unauthorized",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if len(payload.question) > resolved_settings.max_question_chars:
            raise HTTPException(status_code=413, detail="Question is too long")
        if len(payload.call_transcript) > resolved_settings.max_transcript_chars:
            raise HTTPException(status_code=413, detail="Transcript context is too long")
        return await app.state.answer_service.answer(
            payload, getattr(request.state, "request_id", uuid4().hex)
        )

    return app


app = create_app()
