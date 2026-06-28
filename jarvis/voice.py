"""
voice.py — Always-on Background Voice Listener  (JARVIS V1 / V2 core)
=======================================================================
Architecture
------------
  VoiceListener runs in a daemon thread.
  It uses a single Microphone source (calibrated once at startup).
  Phrases are pushed onto a thread-safe queue consumed by the main loop.

Why a queue?
  Speech recognition blocks.  Running it in a thread lets the main
  process stay responsive (status display, reminders, etc.).
"""

from __future__ import annotations

import queue
import threading
import time
from typing import Callable

import speech_recognition as sr

from jarvis.config import (
    SR_CALIBRATION_DURATION,
    SR_DYNAMIC_ENERGY,
    SR_ENERGY_THRESHOLD,
    SR_LANGUAGES,
    SR_LISTEN_TIMEOUT,
    SR_PAUSE_THRESHOLD,
    SR_PHRASE_LIMIT,
    WAKE_WORDS,
)
from jarvis.logger import get_logger

log = get_logger(__name__)


class VoiceListener:
    """
    Continuously listens on the microphone.

    Usage
    -----
        listener = VoiceListener()
        listener.start()
        while True:
            phrase = listener.get_phrase(timeout=1)   # None → nothing heard
            if phrase:
                ...
    """

    def __init__(self) -> None:
        self._recogniser = sr.Recognizer()
        self._recogniser.energy_threshold = SR_ENERGY_THRESHOLD
        self._recogniser.dynamic_energy_threshold = SR_DYNAMIC_ENERGY
        self._recogniser.pause_threshold = SR_PAUSE_THRESHOLD

        self._phrase_queue: queue.Queue[str] = queue.Queue()
        self._running = threading.Event()
        self._thread: threading.Thread | None = None
        self._mic: sr.Microphone | None = None

        # Optional callback fired when wake word is detected
        self._wake_callback: Callable[[], None] | None = None

    # ── Public API ────────────────────────────────────────────────────────────

    def set_wake_callback(self, fn: Callable[[], None]) -> None:
        self._wake_callback = fn

    def start(self) -> None:
        """Calibrate mic once, then launch background listener thread."""
        log.info("Calibrating microphone… (%.1fs)", SR_CALIBRATION_DURATION)
        try:
            with sr.Microphone() as src:
                self._recogniser.adjust_for_ambient_noise(
                    src, duration=SR_CALIBRATION_DURATION
                )
            log.info(
                "Calibration done. Energy threshold → %d",
                int(self._recogniser.energy_threshold),
            )
        except OSError as exc:
            log.error("Microphone not found: %s", exc)
            return

        self._running.set()
        self._thread = threading.Thread(
            target=self._listen_loop, daemon=True, name="jarvis-listener"
        )
        self._thread.start()
        log.info("Background listener started.")

    def stop(self) -> None:
        self._running.clear()
        if self._thread:
            self._thread.join(timeout=3)
        log.info("Listener stopped.")

    def get_phrase(self, timeout: float = 0.1) -> str | None:
        """Return the next recognised phrase or None if queue is empty."""
        try:
            return self._phrase_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    # ── Background loop ───────────────────────────────────────────────────────

    def _listen_loop(self) -> None:
        log.debug("Listener thread running.")
        while self._running.is_set():
            try:
                with sr.Microphone() as src:
                    audio = self._recogniser.listen(
                        src,
                        timeout=SR_LISTEN_TIMEOUT,
                        phrase_time_limit=SR_PHRASE_LIMIT,
                    )
            except sr.WaitTimeoutError:
                continue          # silence — keep going
            except OSError as exc:
                log.warning("Mic I/O error: %s — retrying in 2 s", exc)
                time.sleep(2)
                continue

            text = self._recognise(audio)
            if text:
                log.debug("Heard: %r", text)
                self._phrase_queue.put(text)

    def _recognise(self, audio: sr.AudioData) -> str | None:
        """
        Try each configured language in order, return first successful result.
        """
        for lang in SR_LANGUAGES:
            try:
                text: str = self._recogniser.recognize_google(audio, language=lang)
                return text.strip().lower()
            except sr.UnknownValueError:
                continue
            except sr.RequestError as exc:
                log.warning("Google SR request error (%s): %s", lang, exc)
                return None
        return None


# ── Wake-word utilities ───────────────────────────────────────────────────────

def contains_wake_word(text: str) -> bool:
    """Return True if any wake word appears in *text*."""
    lower = text.lower()
    return any(w in lower for w in WAKE_WORDS)


def strip_wake_word(text: str) -> str:
    """
    Remove the wake word prefix so only the command remains.
    e.g. "jarvis open chrome" → "open chrome"
    """
    lower = text.lower()
    for wake in sorted(WAKE_WORDS, key=len, reverse=True):
        if lower.startswith(wake):
            return text[len(wake):].strip(" ,.")
    return text.strip()