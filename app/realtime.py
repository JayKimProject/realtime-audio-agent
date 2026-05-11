from typing import Any

import httpx

from app.config import settings
from app.tools import tool_schemas


AGENT_INSTRUCTIONS = """
You are a realtime voice AI agent.
Goals:
- Keep conversation natural and concise.
- Recover gracefully from interruptions.
- Use tools when an action is needed.
- Confirm before creating or changing important records.
- Summarize completed actions clearly.
""".strip()


async def create_realtime_session(mode: str = "agent", target_language: str = "English") -> dict[str, Any]:
    """Create an ephemeral Realtime API session for browser WebRTC clients."""
    if mode == "translate":
        model = settings.realtime_translate_model
        instructions = f"Translate live speech into {target_language}. Return translated speech and transcript."
        body: dict[str, Any] = {
            "model": model,
            "modalities": ["audio", "text"],
            "instructions": instructions,
            "voice": settings.voice,
        }
    elif mode == "transcribe":
        model = settings.realtime_transcribe_model
        body = {
            "model": model,
            "modalities": ["text"],
            "instructions": "Stream low-latency transcription deltas as the user speaks.",
        }
    else:
        model = settings.realtime_agent_model
        body = {
            "model": model,
            "modalities": ["audio", "text"],
            "instructions": AGENT_INSTRUCTIONS,
            "voice": settings.voice,
            "tools": tool_schemas(),
            "tool_choice": "auto",
            "turn_detection": {"type": "server_vad"},
        }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{settings.openai_base_url}/realtime/sessions",
            headers={
                "Authorization": f"Bearer {settings.openai_api_key}",
                "Content-Type": "application/json",
            },
            json=body,
        )
        response.raise_for_status()
        return response.json()
