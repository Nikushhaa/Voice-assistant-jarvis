"""
assistant.py — JarvisAssistant  (V1–V5 unified orchestrator)
=============================================================
This is the heart of the system.  It wires together:

  VoiceListener  →  wake-word filter  →  CommandDispatcher
                                               ↓ (no match)
                                           AIBrain
                                               ↓
                                           Speaker

It also manages the ReminderManager, SystemMonitor, and plugin loader.
"""

from __future__ import annotations

import signal
import sys
import time

from jarvis import commands as cmd_module
from jarvis.brain import AIBrain
from jarvis.config import AUTOSTART_ENABLED, RESPONSES
from jarvis.logger import get_logger
from jarvis.monitor import SystemMonitor
from jarvis.plugins import load_all_plugins
from jarvis.reminders import ReminderManager, parse_duration
from jarvis.speech import Speaker
from jarvis.voice import VoiceListener, contains_wake_word, strip_wake_word

log = get_logger(__name__)

# ── Special non-action intents handled inside the assistant ───────────────────
_STOP_WORDS    = {"stop", "exit", "quit", "goodbye", "bye", "shut down jarvis"}
_CONTEXT_RESET = {"forget everything", "clear context", "reset memory", "forget that"}
_SESSION_INFO  = {"session info", "session summary", "how long have you been running"}
_SYSTEM_STATUS = {"status", "how are you", "system status"}
_REMINDER_LIST = {"list reminders", "my reminders", "pending reminders"}


class JarvisAssistant:
    """
    Full-lifecycle JARVIS assistant.

    Usage
    -----
        jarvis = JarvisAssistant()
        jarvis.run()           # blocks until user says "goodbye"
    """

    def __init__(self) -> None:
        log.info("Initialising JARVIS v5.0…")
        self.speaker  = Speaker()
        self.listener = VoiceListener()
        self.brain    = AIBrain()
        self.monitor  = SystemMonitor()
        self.reminders = ReminderManager(callback=self.speaker.say)
        self._running  = False

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def run(self) -> None:
        """Start all subsystems and enter the main loop."""
        self._setup_signals()
        self._startup_sequence()

        # Start background workers
        self.monitor.start()
        self.reminders.start()
        self.listener.start()

        # Load plugins
        count = load_all_plugins(cmd_module)
        if count:
            log.info("%d plugin(s) loaded.", count)

        # Autostart registration
        if AUTOSTART_ENABLED:
            from jarvis import autostart
            autostart.enable()

        self.speaker.respond("greeting")
        self._print_status_bar()

        # ── Main loop ─────────────────────────────────────────────────────────
        self._running = True
        try:
            while self._running:
                phrase = self.listener.get_phrase(timeout=0.2)
                if phrase:
                    self._handle_phrase(phrase)
        except KeyboardInterrupt:
            pass
        finally:
            self._shutdown()

    # ── Phrase routing ────────────────────────────────────────────────────────

    def _handle_phrase(self, phrase: str) -> None:
        """Route a recognised phrase through the full decision pipeline."""

        # ── Step 1: require wake word ─────────────────────────────────────────
        if not contains_wake_word(phrase):
            return

        command = strip_wake_word(phrase)
        log.info("Command received: %r", command)
        self._print_command(command)

        if not command:
            self.speaker.respond("ready")
            return

        # ── Step 2: meta commands (stop, reset, info) ─────────────────────────
        lower = command.lower()

        if any(w in lower for w in _STOP_WORDS):
            self.speaker.respond("farewell")
            time.sleep(1.5)
            self._running = False
            return

        if any(w in lower for w in _CONTEXT_RESET):
            self.speaker.say(self.brain.reset_context())
            return

        if any(w in lower for w in _SESSION_INFO):
            self.speaker.say(self.brain.session_summary())
            return

        if any(w in lower for w in _SYSTEM_STATUS):
            self.speaker.say(self.monitor.format_status())
            return

        if any(w in lower for w in _REMINDER_LIST):
            self.speaker.say(self.reminders.list_reminders())
            return

        # Reminder creation: "remind me in X minutes to ..."
        if "remind" in lower:
            self._handle_reminder(command)
            return

        # ── Step 3: local command dispatch ────────────────────────────────────
        self.speaker.respond("thinking")
        result = cmd_module.dispatch(command)

        if result:
            self.speaker.say(result)
            return

        # ── Step 4: AI brain ──────────────────────────────────────────────────
        log.debug("Routing to AI brain.")
        ai_response, action = self.brain.think(command)

        # If the AI decided to trigger an action, execute it
        if action:
            action_result = self._execute_ai_action(action)
            self.speaker.say(action_result or ai_response)
        else:
            self.speaker.say(ai_response)

    # ── Reminder creation ─────────────────────────────────────────────────────

    def _handle_reminder(self, command: str) -> None:
        """Parse 'remind me in X minutes [to/about ...]' and schedule it."""
        seconds = parse_duration(command)
        if seconds is None:
            self.speaker.say("I couldn't determine the time for the reminder, sir.")
            return

        # Extract the reminder message after "to" or "about"
        import re
        m = re.search(r"\b(?:to|about|that)\b\s+(.+)", command, re.IGNORECASE)
        message = m.group(1).strip() if m else command
        self.speaker.say(self.reminders.add(message, seconds))

    # ── AI action executor ────────────────────────────────────────────────────

    def _execute_ai_action(self, action: dict) -> str | None:
        """
        Execute a structured action returned by the AI brain.
        Action schema: {"action": "open_app"|"open_url"|..., "target": "..."}
        """
        from jarvis import actions as act
        name   = action.get("action", "")
        target = action.get("target", "")

        dispatch_map = {
            "open_app":      lambda: act.open_app(target),
            "open_url":      lambda: act.open_url(target),
            "search_google": lambda: act.search_google(target),
            "screenshot":    lambda: act.take_screenshot(),
            "system_info":   lambda: act.get_system_info(),
        }

        handler = dispatch_map.get(name)
        if handler:
            try:
                return handler()
            except Exception as exc:                       # noqa: BLE001
                log.error("AI action failed (%s → %s): %s", name, target, exc)
        return None

    # ── Startup / shutdown ────────────────────────────────────────────────────

    def _startup_sequence(self) -> None:
        print("\n" + "═" * 58)
        print("  ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗")
        print("  ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝")
        print("  ██║███████║██████╔╝██║   ██║██║███████╗")
        print("  ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║")
        print("  ██║██║  ██║██║  ██║ ╚████╔╝ ██║███████║")
        print("  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝")
        print("  J.A.R.V.I.S  —  Version 5.0.0")
        print("  Just A Rather Very Intelligent System")
        print("═" * 58)
        print("  Say 'Jarvis' followed by your command.")
        print("  Say 'Jarvis goodbye' to shut down.")
        print("═" * 58 + "\n")
        log.info("JARVIS startup complete.")

    def _shutdown(self) -> None:
        log.info("JARVIS shutting down…")
        self.listener.stop()
        self.monitor.stop()
        self.reminders.stop()
        self.speaker.stop()
        print("\n  [JARVIS] Offline. Goodbye, sir.\n")

    def _setup_signals(self) -> None:
        def _handler(sig, frame):
            log.info("Signal %s received — shutting down.", sig)
            self._running = False
            sys.exit(0)

        signal.signal(signal.SIGINT,  _handler)
        signal.signal(signal.SIGTERM, _handler)

    def _print_status_bar(self) -> None:
        snap = self.monitor.snapshot
        print(f"  System: {self.monitor.format_status()}")
        print()

    def _print_command(self, command: str) -> None:
        print(f"\n  ► Command: '{command}'")