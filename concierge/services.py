
"""Service layer bridging Django views with the async Google ADK Runner, session store, and rate limiting."""

import asyncio
import time
from typing import Optional

from django.conf import settings
from django.core.cache import cache
from google.genai import types

from .agent import APP_NAME, create_concierge_runner, session_service
from .tools import current_user_var


def check_rate_limit(identifier: str) -> bool:
    """Allow up to CONCIERGE_RATE_LIMIT_PER_MINUTE requests per rolling 60s window."""
    limit = getattr(settings, "CONCIERGE_RATE_LIMIT_PER_MINUTE", 20)
    bucket = int(time.time() // 60)
    cache_key = f"concierge_rl:{identifier}:{bucket}"

    current_count = cache.get(cache_key, 0)

    if current_count >= limit:
        return False

    cache.set(cache_key, current_count + 1, timeout=70)
    return True


async def _run_adk_turn(user_id: str, session_id: str, message: str) -> str:
    """Ensure ADK session exists and execute a single conversational turn."""

    existing = await session_service.get_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=session_id,
    )

    if existing is None:
        await session_service.create_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id,
        )

    runner = create_concierge_runner()

    user_content = types.Content(
        role="user",
        parts=[types.Part.from_text(text=message)],
    )

    final_reply_parts: list[str] = []

    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=user_content,
    ):
        # Temporary debugging: print ADK events to Django terminal
        print("\n========== ADK EVENT DEBUG ==========")
        print(event)
        print("====================================\n")

        if event.is_final_response() and event.content and event.content.parts:
            for part in event.content.parts:
                if getattr(part, "text", None):
                    final_reply_parts.append(part.text)

    reply = "\n".join(final_reply_parts).strip()

    return reply or (
        "I apologize, I could not generate a response right now. "
        "Please try rephrasing your request."
    )


def send_message_to_concierge(
    message: str,
    session_id: str,
    user: Optional[object] = None,
) -> str:
    """Synchronously execute the Google ADK agent while binding the authenticated Django user context."""

    api_key = getattr(settings, "GOOGLE_API_KEY", "")

    if not api_key:
        raise RuntimeError(
            "GOOGLE_API_KEY is not configured in the server environment. "
            "Please add GOOGLE_API_KEY to your .env file to enable the AI Concierge."
        )

    user_id = (
        f"user_{user.id}"
        if user is not None and getattr(user, "is_authenticated", False)
        else f"anon_{session_id}"
    )

    token = current_user_var.set(user)

    try:
        return asyncio.run(
            _run_adk_turn(
                user_id=user_id,
                session_id=session_id,
                message=message,
            )
        )
    finally:
        current_user_var.reset(token)
