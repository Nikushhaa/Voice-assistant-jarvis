"""
commands.py — Intent Detection & Command Dispatcher  (JARVIS V3)
=================================================================
Instead of brittle exact-match strings, we use a lightweight
intent system:

  1. A command registry maps `Intent` objects to action functions.
  2. Each Intent holds a list of trigger keywords / phrases.
  3. The dispatcher scores every intent and calls the best match.

This makes it trivial to add new commands — just add an Intent.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

from jarvis import actions
from jarvis.logger import get_logger

log = get_logger(__name__)


# ── Intent definition ─────────────────────────────────────────────────────────

@dataclass
class Intent:
    """
    name      : machine-readable label
    triggers  : list of keywords/phrases that activate this intent
                (all lower-case, any word order that includes ALL is a match)
    handler   : callable(text: str) → str   (result spoken back to user)
    priority  : higher wins when scores are equal
    """
    name:     str
    triggers: list[str]
    handler:  Callable[[str], str]
    priority: int = 0

    def score(self, text: str) -> float:
        """
        Return a score in [0, 1] representing how well *text* matches
        this intent.  Uses a simple keyword-coverage approach.
        """
        lower = text.lower()
        matched = sum(1 for t in self.triggers if t in lower)
        if matched == 0:
            return 0.0
        return matched / len(self.triggers)


# ── Helper: extract search query from text ─────────────────────────────────────

_SEARCH_PATTERNS = [
    r"(?:search|google|look up|find|search for)\s+(?:for\s+)?(.+)",
    r"(.+)\s+(?:on google|on the web|online)",
]

def _extract_query(text: str) -> str:
    """Pull the search term out of a search command."""
    for pat in _SEARCH_PATTERNS:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return text


# ── Command registry ──────────────────────────────────────────────────────────

_REGISTRY: list[Intent] = [

    # ── Browser / Web ─────────────────────────────────────────────────────────
    Intent(
        name="open_chrome",
        triggers=["chrome", "browser", "internet", "web browser"],
        handler=lambda t: actions.open_app("chrome"),
        priority=1,
    ),
    Intent(
        name="open_youtube",
        triggers=["youtube"],
        handler=lambda t: actions.open_url("youtube"),
    ),
    Intent(
        name="open_gmail",
        triggers=["gmail", "email", "mail", "inbox"],
        handler=lambda t: actions.open_url("gmail"),
    ),
    Intent(
        name="open_github",
        triggers=["github"],
        handler=lambda t: actions.open_url("github"),
    ),
    Intent(
        name="open_reddit",
        triggers=["reddit"],
        handler=lambda t: actions.open_url("reddit"),
    ),
    Intent(
        name="open_netflix",
        triggers=["netflix"],
        handler=lambda t: actions.open_url("netflix"),
    ),
    Intent(
        name="open_maps",
        triggers=["maps", "google maps", "directions"],
        handler=lambda t: actions.open_url("maps"),
    ),
    Intent(
        name="open_news",
        triggers=["news", "headlines", "current events"],
        handler=lambda t: actions.open_url("news"),
    ),
    Intent(
        name="open_chatgpt",
        triggers=["chatgpt", "chat gpt", "openai"],
        handler=lambda t: actions.open_url("chatgpt"),
    ),
    Intent(
        name="google_search",
        triggers=["search", "google", "look up", "find", "who is", "what is", "how to"],
        handler=lambda t: actions.search_google(_extract_query(t)),
        priority=2,
    ),

    # ── Applications ──────────────────────────────────────────────────────────
    Intent(
        name="open_spotify",
        triggers=["spotify", "music", "song", "play music", "listen"],
        handler=lambda t: actions.open_app("spotify"),
    ),
    Intent(
        name="open_vscode",
        triggers=["vs code", "vscode", "visual studio code", "code editor", "code"],
        handler=lambda t: actions.open_app("vscode"),
    ),
    Intent(
        name="open_notepad",
        triggers=["notepad", "text editor", "note", "write something"],
        handler=lambda t: actions.open_app("notepad"),
    ),
    Intent(
        name="open_calculator",
        triggers=["calculator", "calculate", "math"],
        handler=lambda t: actions.open_app("calculator"),
    ),
    Intent(
        name="open_terminal",
        triggers=["terminal", "powershell", "command prompt", "cmd", "console"],
        handler=lambda t: actions.open_app("terminal"),
    ),
    Intent(
        name="open_task_manager",
        triggers=["task manager", "processes", "running apps"],
        handler=lambda t: actions.open_app("taskmgr"),
    ),
    Intent(
        name="open_discord",
        triggers=["discord"],
        handler=lambda t: actions.open_app("discord"),
    ),
    Intent(
        name="open_telegram",
        triggers=["telegram"],
        handler=lambda t: actions.open_app("telegram"),
    ),
    Intent(
        name="open_steam",
        triggers=["steam", "games", "gaming"],
        handler=lambda t: actions.open_app("steam"),
    ),

    # ── File system ───────────────────────────────────────────────────────────
    Intent(
        name="open_files",
        triggers=["files", "file explorer", "explorer", "my files", "open files"],
        handler=lambda t: actions.open_file_explorer(),
    ),
    Intent(
        name="list_desktop",
        triggers=["desktop files", "what's on desktop", "desktop"],
        handler=lambda t: actions.list_desktop_files(),
    ),

    # ── System info ───────────────────────────────────────────────────────────
    Intent(
        name="cpu_usage",
        triggers=["cpu", "processor", "cpu usage"],
        handler=lambda t: actions.get_cpu_usage(),
    ),
    Intent(
        name="ram_usage",
        triggers=["ram", "memory", "ram usage"],
        handler=lambda t: actions.get_ram_usage(),
    ),
    Intent(
        name="battery",
        triggers=["battery", "power", "charging"],
        handler=lambda t: actions.get_battery_status(),
    ),
    Intent(
        name="system_info",
        triggers=["system", "status", "system info", "system status"],
        handler=lambda t: actions.get_system_info(),
        priority=1,
    ),
    Intent(
        name="get_time",
        triggers=["time", "what time"],
        handler=lambda t: actions.get_current_time(),
    ),
    Intent(
        name="get_date",
        triggers=["date", "what day", "today"],
        handler=lambda t: actions.get_current_date(),
    ),

    # ── Screenshot ────────────────────────────────────────────────────────────
    Intent(
        name="screenshot",
        triggers=["screenshot", "capture screen", "take a screenshot", "screen"],
        handler=lambda t: actions.take_screenshot(),
    ),

    # ── Window management ─────────────────────────────────────────────────────
    Intent(
        name="minimize_all",
        triggers=["minimize", "show desktop", "hide windows"],
        handler=lambda t: actions.minimize_all_windows(),
    ),
    Intent(
        name="lock_screen",
        triggers=["lock", "lock screen", "lock computer"],
        handler=lambda t: actions.lock_screen(),
    ),
    Intent(
        name="shutdown",
        triggers=["shutdown", "shut down", "turn off", "power off"],
        handler=lambda t: actions.shutdown_system(restart=False),
        priority=3,
    ),
    Intent(
        name="restart",
        triggers=["restart", "reboot"],
        handler=lambda t: actions.shutdown_system(restart=True),
        priority=3,
    ),
    Intent(
        name="cancel_shutdown",
        triggers=["cancel shutdown", "abort shutdown", "stop shutdown"],
        handler=lambda t: actions.cancel_shutdown(),
        priority=5,
    ),
]

# ── Public API ────────────────────────────────────────────────────────────────

_MIN_SCORE = 0.25   # below this, no intent is matched


def dispatch(text: str) -> str | None:
    """
    Find the best-matching intent for *text* and execute it.

    Returns
    -------
    str   : the response string from the action
    None  : no intent matched (caller should route to AI)
    """
    if not text:
        return None

    best_intent: Intent | None = None
    best_score: float = 0.0

    for intent in _REGISTRY:
        score = intent.score(text) + intent.priority * 0.01
        if score > best_score:
            best_score = score
            best_intent = intent

    if best_intent is None or best_score < _MIN_SCORE:
        log.debug("No intent match for %r (best=%.2f)", text, best_score)
        return None

    log.info("Intent: %s (score=%.2f) ← %r", best_intent.name, best_score, text)
    try:
        return best_intent.handler(text)
    except Exception as exc:                               # noqa: BLE001
        log.error("Intent handler error (%s): %s", best_intent.name, exc)
        return f"I had trouble with that, sir: {exc}"


def register_intent(intent: Intent) -> None:
    """Register a custom intent at runtime (used by the plugin system)."""
    _REGISTRY.append(intent)
    log.debug("Registered intent: %s", intent.name)