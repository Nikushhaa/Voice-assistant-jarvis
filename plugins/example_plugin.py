"""
example_plugin.py — Example JARVIS Plugin
==========================================
Drop this file (or any .py file) into the plugins/ folder.
JARVIS will auto-discover and load it at startup.

This plugin adds a "joke" command: "Jarvis tell me a joke"
"""

from jarvis.commands import Intent, register_intent
import random

_JOKES = [
    "Why don't scientists trust atoms? Because they make up everything.",
    "I told my computer I needed a break. Now it won't stop sending me Kit-Kat ads.",
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "There are only 10 types of people: those who understand binary and those who don't.",
]


def register(dispatcher) -> None:
    """Called automatically by JARVIS plugin loader."""
    register_intent(Intent(
        name="tell_joke",
        triggers=["joke", "tell me a joke", "make me laugh", "something funny"],
        handler=lambda text: random.choice(_JOKES),
        priority=2,
    ))