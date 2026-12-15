"""Django template view and JSON API endpoints for the AI Hotel Concierge chat."""

import json
import uuid

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods, require_POST

from .services import check_rate_limit, send_message_to_concierge

SESSION_HISTORY_KEY = "concierge_chat_history"
SESSION_ADK_ID_KEY = "concierge_adk_session_id"


def _get_or_create_adk_session_id(request) -> str:
    adk_id = request.session.get(SESSION_ADK_ID_KEY)
    if not adk_id:
        adk_id = f"sess_{uuid.uuid4().hex[:16]}"
        request.session[SESSION_ADK_ID_KEY] = adk_id
    return adk_id


def concierge_page_view(request):
    """Render the dedicated 24/7 AI Concierge chat page."""
    history = request.session.get(SESSION_HISTORY_KEY, [])
    return render(
        request,
        "concierge.html",
        {
            "chat_history": history,
            "suggested_prompts": [
                "Book a room",
                "Request room service",
                "Check my booking",
                "Cancel my reservation",
                "Hotel information",
                "Recommend places to visit",
            ],
        },
    )


@require_POST
def api_concierge_chat(request):
    """Send a natural-language guest message to the Google ADK agent and persist turn history in session."""
    identifier = f"u_{request.user.id}" if request.user.is_authenticated else f"ip_{request.META.get('REMOTE_ADDR', 'local')}"
    if not check_rate_limit(identifier):
        return JsonResponse(
            {"success": False, "error": "Too many messages sent in a short time. Please wait a moment before trying again."},
            status=429,
        )

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"success": False, "error": "Invalid JSON payload."}, status=400)

    message = str(payload.get("message", "")).strip()
    if not message:
        return JsonResponse({"success": False, "error": "Message cannot be empty."}, status=400)
    if len(message) > 2000:
        return JsonResponse({"success": False, "error": "Message exceeds the 2,000-character limit."}, status=400)

    adk_session_id = _get_or_create_adk_session_id(request)

    try:
        reply = send_message_to_concierge(
            message=message,
            session_id=adk_session_id,
            user=request.user if request.user.is_authenticated else None,
        )
    except RuntimeError as exc:
        return JsonResponse({"success": False, "error": str(exc)}, status=503)
    except Exception as exc:
        return JsonResponse(
            {"success": False, "error": f"Unable to process concierge request: {exc}"},
            status=500,
        )

    history = request.session.get(SESSION_HISTORY_KEY, [])
    history.append({"role": "user", "text": message})
    history.append({"role": "assistant", "text": reply})
    request.session[SESSION_HISTORY_KEY] = history[-40:]
    request.session.modified = True

    return JsonResponse(
        {
            "success": True,
            "reply": reply,
            "history": request.session[SESSION_HISTORY_KEY],
        }
    )


@require_http_methods(["GET", "DELETE"])
def api_concierge_history(request):
    """GET: Return saved session chat history. DELETE: Clear conversation and reset ADK session."""
    if request.method == "DELETE":
        request.session[SESSION_HISTORY_KEY] = []
        request.session[SESSION_ADK_ID_KEY] = f"sess_{uuid.uuid4().hex[:16]}"
        request.session.modified = True
        return JsonResponse({"success": True, "history": []})

    history = request.session.get(SESSION_HISTORY_KEY, [])
    return JsonResponse({"success": True, "history": history})
