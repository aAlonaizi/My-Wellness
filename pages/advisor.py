import json
import os
from urllib.parse import quote
from urllib.request import Request, urlopen


class AdvisorError(Exception):
    """Gemini could not provide an answer."""


def gemini_api_key():
    return os.environ.get("GEMINI_API_KEY", "").strip()


def get_gemini_advice(summary, api_key):
    # Send only the three numbers needed for the example prompt.
    safe_summary = {
        "meal_count": summary["meal_count"],
        "total_calories": summary["total_calories"],
        "example_goal": summary["goal"],
    }
    prompt = (
        "Give one short, general tip about keeping a meal log in simple English. "
        "Use these example totals for context. Do not give medical or diet advice. "
        + json.dumps(safe_summary)
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}

    model = os.environ.get("GEMINI_MODEL", "").strip() or "gemini-3.5-flash-lite"
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        + quote(model, safe="")
        + ":generateContent"
    )
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )

    try:
        with urlopen(request, timeout=8) as response:
            result = json.load(response)
        parts = result["candidates"][0]["content"]["parts"]
        advice = " ".join(part.get("text", "") for part in parts if not part.get("thought")).strip()
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError) as error:
        raise AdvisorError("Could not read a Gemini response.") from error

    if not advice:
        raise AdvisorError("Gemini returned an empty answer.")
    return advice
