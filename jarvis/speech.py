"""
speech.py — Text-to-Speech Engine  (JARVIS V1)
================================================
Wraps pyttsx3 (offline, zero-latency) with a graceful fallback.

Design decisions
----------------
* Single engine instance — avoids reinitialising the COM subsystem on Windows.
* Responses are spoken on a dedicated thread so the listener thread
  is never blocked.
* `say()` is thread-safe: callers can call it from any thread.
"""

from __future__ import annotations

import random
import threading
from typing import Any

from jarvis.config import RESPONSES, TTS_RATE, TTS_VOICE_GENDER, TTS_VOLUME
from jarvis.logger import get_logger

log = get_logger(__name__)

# Lazy import — pyttsx3 is optional; skip gracefully if absent
try:
    import pyttsx3                          # type: ignore[import]
    _PYTTSX3_AVAILABLE = True
except ImportError:
    _PYTTSX3_AVAILABLE = False
    log.warning("pyttsx3 not installed — voice output disabled. "
                "Install with: pip install pyttsx3")


class Speaker:
    """
    Thread-safe TTS speaker.

    Usage
    -----
        speaker = Speaker()
        speaker.say("Hello, sir.")
        speaker.respond("ready")      # picks a random canned response
    """

    def __init__(self) -> None:
        self._engine: Any = None
        self._lock = threading.Lock()
        self._tts_thread: threading.Thread | None = None
        self._queue: list[str] = []
        self._queue_event = threading.Event()
        self._running = False

        if _PYTTSX3_AVAILABLE:
            self._init_engine()
            self._start_worker()

    # ── Initialisation ────────────────────────────────────────────────────────

    def _init_engine(self) -> None:
        try:
            self._engine = pyttsx3.init()
            self._engine.setProperty("rate", TTS_RATE)
            self._engine.setProperty("volume", TTS_VOLUME)
            self._set_voice()
            log.info("TTS engine ready. Rate=%d, Volume=%.2f", TTS_RATE, TTS_VOLUME)
        except Exception as exc:                            # noqa: BLE001
            log.error("TTS init failed: %s", exc)
            self._engine = None

    def _set_voice(self) -> None:
        """Pick a voice matching the requested gender if available."""
        if not self._engine:
            return
        voices = self._engine.getProperty("voices")
        gender_key = TTS_VOICE_GENDER.lower()
        for voice in voices:
            if gender_key in voice.name.lower() or gender_key in (voice.id or "").lower():
                self._engine.setProperty("voice", voice.id)
                log.debug("TTS voice: %s", voice.name)
                return
        # Fallback: first available voice
        if voices:
            self._engine.setProperty("voice", voices[0].id)

    # ── Worker thread ──────────────────────────────────────────────────────────

    def _start_worker(self) -> None:
        self._running = True
        self._tts_thread = threading.Thread(
            target=self._worker, daemon=True, name="jarvis-speaker"
        )
        self._tts_thread.start()

    def _worker(self) -> None:
        while self._running:
            self._queue_event.wait()
            self._queue_event.clear()
            while self._queue:
                with self._lock:
                    text = self._queue.pop(0)
                self._speak_now(text)

    def _speak_now(self, text: str) -> None:
        if self._engine is None:
            print(f"[JARVIS] {text}")
            return
        try:
            self._engine.say(text)
            self._engine.runAndWait()
        except Exception as exc:                            # noqa: BLE001
            log.debug("TTS error (non-fatal): %s", exc)
            print(f"[JARVIS] {text}")

    # ── Public API ────────────────────────────────────────────────────────────

    def say(self, text: str) -> None:
        """Queue *text* for speech output."""
        log.info("JARVIS says: %s", text)
        if not _PYTTSX3_AVAILABLE or self._engine is None:
            print(f"\n  🔊 JARVIS: {text}\n")
            return
        with self._lock:
            self._queue.append(text)
        self._queue_event.set()

    def respond(self, key: str) -> None:
        """Speak a random canned response for the given *key*."""
        options = RESPONSES.get(key, RESPONSES["unknown"])
        self.say(random.choice(options))

    def stop(self) -> None:
        self._running = False
        self._queue_event.set()