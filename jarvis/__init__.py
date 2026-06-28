"""
JARVIS — Iron Man–style AI Desktop Assistant
=============================================
Package init: exposes the main assistant class.
"""

__version__ = "5.0.0"
__author__  = "JARVIS Project"

def __getattr__(name: str):
    """Lazy import — avoids loading hardware modules at package import time."""
    if name == "JarvisAssistant":
        from jarvis.assistant import JarvisAssistant
        return JarvisAssistant
    raise AttributeError(f"module 'jarvis' has no attribute {name!r}")

__all__ = ["JarvisAssistant"]