"""Run a local microphone demo against a configured Sarvam Voice Agent."""

import asyncio
import sys
from typing import Any

from pydantic import SecretStr

from sahay.config import get_settings


async def main() -> None:
    settings = get_settings()
    required = {
        "SARVAM_API_KEY": settings.sarvam_api_key.get_secret_value(),
        "SARVAM_ORG_ID": settings.sarvam_org_id,
        "SARVAM_WORKSPACE_ID": settings.sarvam_workspace_id,
        "SARVAM_APP_ID": settings.sarvam_app_id,
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        raise SystemExit(
            "Configure these values in .env before starting the local voice demo: "
            + ", ".join(missing)
        )

    try:
        from sarvam_conv_ai_sdk import (
            AsyncDefaultAudioInterface,
            AsyncSamvaadAgent,
            InteractionConfig,
            InteractionType,
            Role,
            ServerTranscriptMsg,
        )
        from sarvam_conv_ai_sdk.messages.types import UserIdentifierType
    except ImportError as exc:
        raise SystemExit(
            "Install the optional demo dependencies with: "
            "python -m pip install -r requirements-demo.txt"
        ) from exc

    async def on_transcript(message: ServerTranscriptMsg) -> None:
        speaker = "You" if message.role == Role.USER else "SAHAY"
        print(f"{speaker}: {message.content}")

    async def on_event(event: Any) -> None:
        event_type = getattr(event, "type", None) or type(event).__name__
        print(f"[voice event: {event_type}]")

    config = InteractionConfig(
        user_identifier_type=UserIdentifierType.CUSTOM,
        user_identifier="local-demo",
        org_id=settings.sarvam_org_id,
        workspace_id=settings.sarvam_workspace_id,
        app_id=settings.sarvam_app_id,
        interaction_type=InteractionType.CALL,
        sample_rate=16000,
    )
    agent = AsyncSamvaadAgent(
        api_key=SecretStr(settings.sarvam_api_key.get_secret_value()),
        config=config,
        audio_interface=AsyncDefaultAudioInterface(input_sample_rate=16000),
        transcript_callback=on_transcript,
        event_callback=on_event,
    )
    print("Starting SAHAY local voice session. Press Ctrl+C to stop.")
    await agent.start()
    try:
        await agent.wait_for_connect(timeout=10.0)
        await agent.wait_for_disconnect()
    finally:
        await agent.stop()


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nLocal voice session stopped.")
