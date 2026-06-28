"""
autostart.py — Windows Startup Registration  (JARVIS V5)
=========================================================
Register / remove JARVIS from Windows startup via the Registry.
Runs silently on Windows; no-ops on other platforms.
"""

from __future__ import annotations

import platform
import sys
from pathlib import Path

from jarvis.logger import get_logger

log = get_logger(__name__)

_REG_KEY = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"
_APP_NAME = "JARVIS"


def _winreg():
    try:
        import winreg
        return winreg
    except ImportError:
        return None


def enable() -> str:
    """Register JARVIS to launch at Windows startup."""
    if platform.system() != "Windows":
        return "Autostart is Windows-only, sir."

    winreg = _winreg()
    if winreg is None:
        return "winreg not available."

    exe = sys.executable
    script = str(Path(__file__).resolve().parent.parent / "main.py")
    command = f'"{exe}" "{script}"'

    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, _REG_KEY, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, _APP_NAME, 0, winreg.REG_SZ, command)
        winreg.CloseKey(key)
        log.info("Autostart enabled.")
        return "JARVIS will now start automatically with Windows, sir."
    except OSError as exc:
        log.error("Autostart enable failed: %s", exc)
        return f"Could not enable autostart: {exc}"


def disable() -> str:
    """Remove JARVIS from Windows startup."""
    if platform.system() != "Windows":
        return "Autostart is Windows-only, sir."

    winreg = _winreg()
    if winreg is None:
        return "winreg not available."

    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, _REG_KEY, 0, winreg.KEY_SET_VALUE)
        winreg.DeleteValue(key, _APP_NAME)
        winreg.CloseKey(key)
        log.info("Autostart disabled.")
        return "JARVIS removed from startup, sir."
    except FileNotFoundError:
        return "JARVIS was not in startup registry, sir."
    except OSError as exc:
        return f"Could not disable autostart: {exc}"


def status() -> bool:
    """Return True if JARVIS is currently registered for autostart."""
    if platform.system() != "Windows":
        return False
    winreg = _winreg()
    if winreg is None:
        return False
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, _REG_KEY, 0, winreg.KEY_READ)
        winreg.QueryValueEx(key, _APP_NAME)
        winreg.CloseKey(key)
        return True
    except (FileNotFoundError, OSError):
        return False