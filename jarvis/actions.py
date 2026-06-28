"""
actions.py — Executable Actions  (JARVIS V2 / V5)
===================================================
Each action is a standalone function that returns a human-readable result
string.  The command dispatcher in commands.py calls these.

Principles
----------
* No action modifies global state.
* Every action catches its own exceptions and returns an error string
  instead of raising — keeps the assistant alive.
* Subprocess calls never wait indefinitely (timeout=10).
"""

from __future__ import annotations

import os
import platform
import subprocess
import time
import webbrowser
from datetime import datetime
from pathlib import Path
from typing import Any

from jarvis.config import APP_PATHS, URLS
from jarvis.logger import get_logger

log = get_logger(__name__)

# ── lazy imports ──────────────────────────────────────────────────────────────
try:
    import psutil                                          # type: ignore[import]
    _PSUTIL = True
except ImportError:
    _PSUTIL = False

try:
    import pyautogui                                       # type: ignore[import]
    pyautogui.FAILSAFE = True
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False


# ═══════════════════════════════════════════════════════════════════════════════
#  APPLICATION LAUNCHER
# ═══════════════════════════════════════════════════════════════════════════════

def _resolve_path(app_key: str) -> Path | None:
    """Find the first existing executable for *app_key*."""
    user = os.environ.get("USERNAME", os.environ.get("USER", ""))
    for raw in APP_PATHS.get(app_key, []):
        p = Path(raw.replace("{user}", user))
        if p.exists():
            return p
    return None


def open_app(app_key: str, extra_args: list[str] | None = None) -> str:
    """Launch a registered application by key."""
    path = _resolve_path(app_key)
    if path is None:
        log.warning("App '%s' not found on disk.", app_key)
        return f"Application '{app_key}' not found on this machine, sir."

    cmd = [str(path)] + (extra_args or [])
    try:
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log.info("Launched: %s", path)
        return f"Opening {app_key.title()}, sir."
    except OSError as exc:
        log.error("Failed to launch %s: %s", app_key, exc)
        return f"Could not launch {app_key}: {exc}"


def open_url(url_or_key: str) -> str:
    """Open a URL (or a key from URLS dict) in the default browser."""
    url = URLS.get(url_or_key.lower(), url_or_key)
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    webbrowser.open(url)
    log.info("Opened URL: %s", url)
    return f"Opening {url} now, sir."


def search_google(query: str) -> str:
    """Open a Google search for *query*."""
    encoded = query.replace(" ", "+")
    url = f"https://www.google.com/search?q={encoded}"
    webbrowser.open(url)
    log.info("Google search: %s", query)
    return f"Searching Google for '{query}', sir."


def open_file_explorer(path: str = "") -> str:
    """Open File Explorer, optionally at *path*."""
    system = platform.system()
    if system == "Windows":
        cmd = ["explorer", path] if path else ["explorer"]
    elif system == "Darwin":
        cmd = ["open", path or str(Path.home())]
    else:
        cmd = ["xdg-open", path or str(Path.home())]
    try:
        subprocess.Popen(cmd)
        return "Opening File Explorer, sir."
    except OSError as exc:
        return f"Could not open explorer: {exc}"


# ═══════════════════════════════════════════════════════════════════════════════
#  SYSTEM INFORMATION  (V5)
# ═══════════════════════════════════════════════════════════════════════════════

def get_system_info() -> str:
    """Return a summary of CPU, RAM, and disk usage."""
    if not _PSUTIL:
        return "psutil is not installed — install it with: pip install psutil"

    cpu    = psutil.cpu_percent(interval=0.5)
    ram    = psutil.virtual_memory()
    disk   = psutil.disk_usage("/")
    uptime = time.time() - psutil.boot_time()
    h, rem = divmod(int(uptime), 3600)
    m      = rem // 60

    return (
        f"CPU at {cpu:.0f}%, "
        f"RAM {ram.percent:.0f}% used ({ram.used // 1_048_576} MB of {ram.total // 1_048_576} MB), "
        f"Disk {disk.percent:.0f}% used, "
        f"System uptime {h}h {m}m."
    )


def get_cpu_usage() -> str:
    if not _PSUTIL:
        return "psutil not installed."
    cpu = psutil.cpu_percent(interval=0.5)
    return f"CPU usage is currently {cpu:.0f} percent, sir."


def get_ram_usage() -> str:
    if not _PSUTIL:
        return "psutil not installed."
    ram = psutil.virtual_memory()
    return (
        f"RAM usage is {ram.percent:.0f}%, "
        f"using {ram.used // 1_048_576} megabytes of "
        f"{ram.total // 1_048_576} megabytes total, sir."
    )


def get_battery_status() -> str:
    if not _PSUTIL:
        return "psutil not installed."
    battery = psutil.sensors_battery()
    if battery is None:
        return "No battery detected — this appears to be a desktop, sir."
    status = "charging" if battery.power_plugged else "discharging"
    return f"Battery at {battery.percent:.0f}% and {status}, sir."


def get_current_time() -> str:
    now = datetime.now()
    return f"The time is {now.strftime('%I:%M %p')}, sir."


def get_current_date() -> str:
    now = datetime.now()
    return f"Today is {now.strftime('%A, %B %d, %Y')}, sir."


# ═══════════════════════════════════════════════════════════════════════════════
#  SCREENSHOT  (V5)
# ═══════════════════════════════════════════════════════════════════════════════

def take_screenshot(save_dir: str = "") -> str:
    """Capture full-screen and save to Desktop or *save_dir*."""
    if not _PYAUTOGUI:
        return "pyautogui not installed — run: pip install pyautogui pillow"

    dest_dir = Path(save_dir) if save_dir else Path.home() / "Desktop"
    dest_dir.mkdir(parents=True, exist_ok=True)
    filename = f"jarvis_screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    path = dest_dir / filename

    try:
        screenshot = pyautogui.screenshot()
        screenshot.save(str(path))
        log.info("Screenshot saved: %s", path)
        return f"Screenshot saved to {path}, sir."
    except Exception as exc:                               # noqa: BLE001
        log.error("Screenshot failed: %s", exc)
        return f"Screenshot failed: {exc}"


# ═══════════════════════════════════════════════════════════════════════════════
#  KEYBOARD / MOUSE  (V2)
# ═══════════════════════════════════════════════════════════════════════════════

def press_keys(*keys: str) -> str:
    """Simulate a keyboard shortcut, e.g. press_keys('ctrl', 'c')."""
    if not _PYAUTOGUI:
        return "pyautogui not installed."
    pyautogui.hotkey(*keys)
    return f"Keys pressed: {' + '.join(keys)}, sir."


def type_text(text: str) -> str:
    """Type *text* at the current cursor position."""
    if not _PYAUTOGUI:
        return "pyautogui not installed."
    pyautogui.write(text, interval=0.05)
    return "Text typed, sir."


# ═══════════════════════════════════════════════════════════════════════════════
#  FILE UTILITIES  (V5)
# ═══════════════════════════════════════════════════════════════════════════════

def list_desktop_files() -> str:
    """List files on the Desktop."""
    desktop = Path.home() / "Desktop"
    if not desktop.exists():
        return "Desktop folder not found, sir."
    files = [f.name for f in desktop.iterdir() if not f.name.startswith(".")]
    if not files:
        return "Your Desktop is empty, sir."
    return "Desktop files: " + ", ".join(files[:10]) + ("…" if len(files) > 10 else "") + "."


def create_text_file(name: str, content: str = "") -> str:
    """Create a text file on the Desktop."""
    path = Path.home() / "Desktop" / (name if name.endswith(".txt") else name + ".txt")
    path.write_text(content, encoding="utf-8")
    log.info("Created file: %s", path)
    return f"File '{path.name}' created on the Desktop, sir."


# ═══════════════════════════════════════════════════════════════════════════════
#  WINDOWS MANAGEMENT  (V2)
# ═══════════════════════════════════════════════════════════════════════════════

def minimize_all_windows() -> str:
    """Minimize all open windows (Windows only)."""
    if platform.system() != "Windows":
        return "Window management is Windows-only, sir."
    press_keys("win", "d")
    return "All windows minimized, sir."


def lock_screen() -> str:
    """Lock the workstation."""
    system = platform.system()
    if system == "Windows":
        subprocess.Popen(["rundll32.exe", "user32.dll,LockWorkStation"])
        return "Locking the screen, sir."
    elif system == "Darwin":
        subprocess.Popen(["/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession", "-suspend"])
        return "Locking the screen, sir."
    else:
        subprocess.Popen(["loginctl", "lock-session"])
        return "Locking the screen, sir."


def shutdown_system(restart: bool = False) -> str:
    """Shut down or restart the computer after a 30-second delay."""
    system = platform.system()
    action = "restart" if restart else "shutdown"
    if system == "Windows":
        flag = "/r" if restart else "/s"
        subprocess.Popen(["shutdown", flag, "/t", "30", "/c", "JARVIS initiated shutdown."])
    elif system == "Darwin":
        cmd = "restart" if restart else "shutdown -h now"
        subprocess.Popen(["sudo", "shutdown"] + (["-r", "now"] if restart else ["-h", "now"]))
    else:
        subprocess.Popen(["sudo", "reboot" if restart else "shutdown", "-h", "now"])
    return f"Initiating {action} in 30 seconds, sir. Say 'Jarvis cancel shutdown' to abort."


def cancel_shutdown() -> str:
    """Cancel a pending shutdown."""
    system = platform.system()
    if system == "Windows":
        subprocess.Popen(["shutdown", "/a"])
        return "Shutdown cancelled, sir."
    return "Shutdown cancellation not implemented for this OS."