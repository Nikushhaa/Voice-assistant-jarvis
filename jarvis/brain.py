"""
brain.py — AI Reasoning Layer  (JARVIS V4)
===========================================
Sends text to the Claude API (claude-sonnet-4-6) and manages
conversation history so JARVIS feels contextual and intelligent.

The brain is consulted ONLY when the local command dispatcher
(commands.py) cannot match an intent.  This keeps latency low
for common commands and only uses the API for open-ended queries.

Architecture
------------
  Voice input
      ↓
  WakeWord filter (voice.py)
      ↓
  Command dispatcher (commands.py) ──→ [found] → action → speak
      ↓ [not found]
  AI Brain (this file) ──→ Claude API → speak response
"""

from __future__ import annotations

import json
import re
import time
from collections import deque
from typing import Any

from jarvis.config import AI_CONTEXT_LIMIT, AI_MAX_TOKENS, AI_MODEL, AI_SYSTEM_PROMPT
from jarvis.logger import get_logger

log = get_logger(__name__)

# Lazy import — requests is usually available; graceful fallback otherwise
try:
    import requests as _requests
    _REQUESTS_OK = True
except ImportError:
    _REQUESTS_OK = False
    log.warning("requests not installed — AI brain disabled. pip install requests")

_API_URL = "https://api.anthropic.com/v1/messages"
_API_HEADERS = {
    "Content-Type": "application/json",
    "anthropic-version": "2023-06-01",
    # NOTE: In production, set ANTHROPIC_API_KEY environment variable.
    # The key is injected at runtime from the environment, not hardcoded.
}


# ── Action-extraction helpers ─────────────────────────────────────────────────

_ACTION_RE = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL)


def _extract_action(text: str) -> dict[str, Any] | None:
    """
    If the AI returns a JSON action block, parse and return it.
    e.g.  ```json\n{"action": "open_app", "target": "chrome"}\n```
    """
    m = _ACTION_RE.search(text)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError:
        return None


def _clean_response(text: str) -> str:
    """Strip action blocks so only the spoken part remains."""
    return _ACTION_RE.sub("", text).strip()


# ── AI Brain ──────────────────────────────────────────────────────────────────

class AIBrain:
    """
    Manages conversation history and talks to Claude.

    Usage
    -----
        brain = AIBrain()
        response_text, action = brain.think("What is the weather like?")
        # action is None or a dict with {"action": ..., "target": ...}
    """

    def __init__(self) -> None:
        # deque automatically drops oldest turns when limit is reached
        self._history: deque[dict[str, str]] = deque(maxlen=AI_CONTEXT_LIMIT * 2)
        self._session_start = time.time()

    # ── Public API ────────────────────────────────────────────────────────────

    def think(self, user_input: str) -> tuple[str, dict[str, Any] | None]:
        """
        Send *user_input* to Claude with conversation history.

        Returns
        -------
        (response_text, action_dict | None)
        """
        if not _REQUESTS_OK:
            return "AI module requires the 'requests' library, sir.", None

        self._history.append({"role": "user", "content": user_input})

        try:
            reply = self._call_api()
        except Exception as exc:                           # noqa: BLE001
            log.error("AI API error: %s", exc)
            self._history.pop()    # remove failed turn
            return "I encountered an error reaching the AI, sir.", None

        self._history.append({"role": "assistant", "content": reply})

        action = _extract_action(reply)
        spoken = _clean_response(reply)
        return spoken, action

    def reset_context(self) -> str:
        """Clear conversation history."""
        self._history.clear()
        return "Context cleared. Starting fresh, sir."

    def session_summary(self) -> str:
        """Return a brief summary of the current session."""
        uptime = int(time.time() - self._session_start)
        turns  = len(self._history) // 2
        m, s   = divmod(uptime, 60)
        return (
            f"Session running for {m} minutes, "
            f"{turns} conversation turns so far, sir."
        )

    # ── Internal ──────────────────────────────────────────────────────────────

    def _call_api(self) -> str:
        import os
        api_key = os.environ.get("ANTHROPIC_API_KEY", "")

        headers = {**_API_HEADERS}
        if api_key:
            headers["x-api-key"] = api_key

        payload = {
            "model":      AI_MODEL,
            "max_tokens": AI_MAX_TOKENS,
            "system":     AI_SYSTEM_PROMPT,
            "messages":   list(self._history),
        }

        resp = _requests.post(_API_URL, json=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        # Extract text from content blocks
        content = data.get("content", [])
        texts = [block["text"] for block in content if block.get("type") == "text"]
        return " ".join(texts).strip() or "(no response)"