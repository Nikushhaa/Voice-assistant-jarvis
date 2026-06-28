"""
reminders.py — Timer & Reminder System  (JARVIS V5)
=====================================================
Reminders run on a dedicated background thread.
They fire a callback (usually Speaker.say) when they come due.
"""

from __future__ import annotations

import re
import threading
import time
from dataclasses import dataclass, field
from typing import Callable

from jarvis.config import MAX_REMINDERS
from jarvis.logger import get_logger

log = get_logger(__name__)

# ── Time-parsing patterns ─────────────────────────────────────────────────────
_TIME_PATTERNS = [
    (r"(\d+)\s*(?:seconds?|secs?|s\b)",   1),
    (r"(\d+)\s*(?:minutes?|mins?|m\b)",   60),
    (r"(\d+)\s*(?:hours?|hrs?|h\b)",      3600),
]


def parse_duration(text: str) -> int | None:
    """
    Extract a duration in seconds from natural-language text.
    e.g. "remind me in 20 minutes" → 1200
    """
    total = 0
    found = False
    for pattern, multiplier in _TIME_PATTERNS:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            total += int(m.group(1)) * multiplier
            found = True
    return total if found else None


@dataclass
class Reminder:
    id:        int
    message:   str
    due_at:    float          # Unix timestamp
    fired:     bool = False


class ReminderManager:
    """
    Stores and fires reminders.

    Usage
    -----
        rm = ReminderManager(callback=speaker.say)
        rm.start()
        rm.add("Check the oven", 600)   # fires in 10 minutes
    """

    def __init__(self, callback: Callable[[str], None]) -> None:
        self._callback = callback
        self._reminders: list[Reminder] = []
        self._lock = threading.Lock()
        self._next_id = 1
        self._running = False
        self._thread: threading.Thread | None = None

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def start(self) -> None:
        self._running = True
        self._thread = threading.Thread(
            target=self._loop, daemon=True, name="jarvis-reminders"
        )
        self._thread.start()
        log.debug("Reminder manager started.")

    def stop(self) -> None:
        self._running = False

    # ── Public API ────────────────────────────────────────────────────────────

    def add(self, message: str, seconds: int) -> str:
        """Schedule a reminder *seconds* from now. Returns confirmation."""
        if len(self._reminders) >= MAX_REMINDERS:
            return "Reminder limit reached, sir."

        due = time.time() + seconds
        with self._lock:
            r = Reminder(id=self._next_id, message=message, due_at=due)
            self._next_id += 1
            self._reminders.append(r)

        mins, secs = divmod(seconds, 60)
        hrs,  mins = divmod(mins, 60)
        parts = []
        if hrs:  parts.append(f"{hrs} hour{'s' if hrs != 1 else ''}")
        if mins: parts.append(f"{mins} minute{'s' if mins != 1 else ''}")
        if secs: parts.append(f"{secs} second{'s' if secs != 1 else ''}")
        human = " and ".join(parts)

        log.info("Reminder #%d set for %s: %r", r.id, human, message)
        return f"Reminder set for {human} from now, sir."

    def list_reminders(self) -> str:
        with self._lock:
            pending = [r for r in self._reminders if not r.fired]
        if not pending:
            return "No pending reminders, sir."
        lines = []
        for r in pending:
            remaining = max(0, r.due_at - time.time())
            m, s = divmod(int(remaining), 60)
            lines.append(f"'{r.message}' in {m}m {s}s")
        return "Pending reminders: " + "; ".join(lines) + "."

    # ── Background loop ───────────────────────────────────────────────────────

    def _loop(self) -> None:
        while self._running:
            now = time.time()
            with self._lock:
                for r in self._reminders:
                    if not r.fired and now >= r.due_at:
                        r.fired = True
                        self._fire(r)
                # Prune old fired reminders
                self._reminders = [
                    r for r in self._reminders
                    if not r.fired or (now - r.due_at) < 300
                ]
            time.sleep(0.5)

    def _fire(self, reminder: Reminder) -> None:
        log.info("Reminder fired: %r", reminder.message)
        self._callback(f"Sir, reminder: {reminder.message}")