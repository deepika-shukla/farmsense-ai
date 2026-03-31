"""
FastAPI application — exposes FarmSense AI via REST endpoints.
Accepts text, voice (audio), and image inputs from mobile clients.
"""

import base64
import logging
import uuid
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

from agents import root_agent
from config import settings

logger = logging.getLogger(__name__)

# ─── Session Service (in-memory for prototype; swap for Redis in prod) ────────
session_service = InMemorySessionService()
APP_NAME = "farmsense"

runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("FarmSense AI starting up...")
    yield
    logger.info("FarmSense AI shutting down.")


app = FastAPI(
    title="FarmSense AI",
    description=(
        "Multilingual Gen AI agricultural assistant for APAC smallholder farmers. "
        "Powered by Google ADK, MCP, and AlloyDB AI."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Tighten to specific origins in production
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


# ─── Request / Response models ────────────────────────────────────────────────

class TextQueryRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str | None = Field(default=None)
    language_hint: str | None = Field(default=None, description="BCP-47 language code hint")
    location: dict | None = Field(
        default=None,
        description="Optional {'lat': float, 'lon': float, 'country_code': str}",
    )


class AgentResponse(BaseModel):
    session_id: str
    reply: str
    detected_language: str | None = None


# ─── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/health", summary="Health check")
async def health():
    return {"status": "ok", "model": settings.GEMINI_MODEL}


@app.post(
    "/chat",
    response_model=AgentResponse,
    summary="Send a text message to FarmSense AI",
)
async def chat(req: TextQueryRequest):
    session_id = req.session_id or str(uuid.uuid4())

    # Enrich message with optional context
    context_parts = []
    if req.location:
        loc = req.location
        context_parts.append(
            f"[Farmer location: lat={loc.get('lat')}, lon={loc.get('lon')}, "
            f"country={loc.get('country_code', 'unknown')}]"
        )
    if req.language_hint:
        context_parts.append(f"[Language hint: {req.language_hint}]")

    full_message = (" ".join(context_parts) + " " + req.message).strip() if context_parts else req.message

    from google.adk.sessions import Session
    from google.genai import types as genai_types

    session = await session_service.get_session(
        app_name=APP_NAME, user_id="farmer", session_id=session_id
    )
    if session is None:
        session = await session_service.create_session(
            app_name=APP_NAME, user_id="farmer", session_id=session_id
        )

    content = genai_types.Content(
        role="user",
        parts=[genai_types.Part(text=full_message)],
    )

    reply_text = ""
    async for event in runner.run_async(
        user_id="farmer",
        session_id=session_id,
        new_message=content,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            reply_text = event.content.parts[0].text

    return AgentResponse(session_id=session_id, reply=reply_text)


@app.post(
    "/analyse-image",
    response_model=AgentResponse,
    summary="Upload a crop image for disease/pest diagnosis",
)
async def analyse_image(
    image: Annotated[UploadFile, File(description="Crop image (JPEG/PNG, max 5MB)")],
    message: Annotated[str, Form()] = "What disease or problem does this crop have?",
    session_id: Annotated[str | None, Form()] = None,
):
    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported image type. Allowed: {', '.join(allowed_types)}",
        )

    contents = await image.read()
    if len(contents) > 5 * 1024 * 1024:  # 5 MB limit
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Image exceeds 5 MB limit.",
        )

    image_b64 = base64.b64encode(contents).decode("utf-8")
    session_id = session_id or str(uuid.uuid4())

    # Include image as base64 in the agent message
    full_message = (
        f"{message}\n\n[IMAGE_BASE64:{image.content_type}:{image_b64}]"
    )

    from google.adk.sessions import Session
    from google.genai import types as genai_types

    session = await session_service.get_session(
        app_name=APP_NAME, user_id="farmer", session_id=session_id
    )
    if session is None:
        session = await session_service.create_session(
            app_name=APP_NAME, user_id="farmer", session_id=session_id
        )

    content = genai_types.Content(
        role="user",
        parts=[
            genai_types.Part(
                inline_data=genai_types.Blob(
                    mime_type=image.content_type,
                    data=contents,
                )
            ),
            genai_types.Part(text=message),
        ],
    )

    reply_text = ""
    async for event in runner.run_async(
        user_id="farmer",
        session_id=session_id,
        new_message=content,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            reply_text = event.content.parts[0].text

    return AgentResponse(session_id=session_id, reply=reply_text)


@app.delete("/session/{session_id}", summary="Clear a conversation session")
async def clear_session(session_id: str):
    await session_service.delete_session(
        app_name=APP_NAME, user_id="farmer", session_id=session_id
    )
    return {"message": f"Session {session_id} cleared."}
